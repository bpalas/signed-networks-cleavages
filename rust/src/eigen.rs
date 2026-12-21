//! Thick-restart Lanczos adapted from bpalas/signed-kernels-bench
//! 38263b6, rust/src/eig.rs (MIT, Benjamín Palacios Santana).
use crate::graph::ActiveGraph;
use anyhow::{Context, Result, bail, ensure};

use nalgebra::{DMatrix, SymmetricEigen};
use rand::{Rng, SeedableRng};
use rand_xoshiro::Xoshiro256PlusPlus;
use std::f64::consts::FRAC_1_SQRT_2;

fn matvec(a: &ActiveGraph, x: &[f64], y: &mut [f64]) {
    for (i, yi) in y.iter_mut().enumerate() {
        *yi = (a.offsets[i]..a.offsets[i + 1])
            .map(|k| f64::from(a.signs[k]) * x[a.neighbors[k]])
            .sum();
    }
}

const BASIS: usize = 60;
const KEEP: usize = 20;
const TOL: f64 = 1e-10;
const BREAKDOWN: f64 = 1e-14;
const MAX_RESTARTS: usize = 1000;
const CHUNK: usize = 512;

fn dot(a: &[f64], b: &[f64]) -> f64 {
    let (ca, ra) = a.as_chunks::<8>();
    let (cb, rb) = b.as_chunks::<8>();
    let tail: f64 = ra.iter().zip(rb).map(|(x, y)| x * y).sum();
    let mut acc = [0.0f64; 8];
    for (x, y) in ca.iter().zip(cb) {
        for i in 0..8 {
            acc[i] += x[i] * y[i];
        }
    }
    acc.iter().sum::<f64>() + tail
}

fn axpy(c: f64, x: &[f64], y: &mut [f64]) {
    y.iter_mut().zip(x).for_each(|(yv, xv)| *yv += c * xv);
}

fn column(v: &[f64], n: usize, i: usize) -> &[f64] {
    &v[i * n..(i + 1) * n]
}

fn rows(n: usize) -> impl Iterator<Item = std::ops::Range<usize>> {
    (0..n).step_by(CHUNK).map(move |r| r..(r + CHUNK).min(n))
}

fn orthogonalize(v: &[f64], n: usize, cols: usize, w: &mut [f64], h: &mut [f64]) -> f64 {
    let before = dot(w, w).sqrt();
    for (i, coeff) in h.iter_mut().take(cols).enumerate() {
        *coeff = dot(column(v, n, i), w);
    }
    for (i, coeff) in h.iter_mut().take(cols).enumerate() {
        axpy(-*coeff, column(v, n, i), w);
    }
    let after = dot(w, w).sqrt();
    if after >= FRAC_1_SQRT_2 * before {
        return after;
    }
    for (i, coeff) in h.iter_mut().take(cols).enumerate() {
        let c = dot(column(v, n, i), w);
        *coeff += c;
        axpy(-c, column(v, n, i), w);
    }
    dot(w, w).sqrt()
}

/// Largest algebraic eigenpair, oriented by the largest absolute component.
pub fn leading_eigen(a: &ActiveGraph) -> Result<(f64, Vec<f64>)> {
    let n = a.nodes.len();
    ensure!(n > 0, "empty graph");
    // Match SignedRoles' small-graph path. Keep the same residual check.
    if n <= 100 {
        return dense_leading(a);
    }
    match solve(a, MAX_RESTARTS) {
        Err(error) if n <= 2000 => {
            dense_leading(a).with_context(|| format!("dense fallback after {error}"))
        }
        result => result,
    }
}

fn dense_leading(a: &ActiveGraph) -> Result<(f64, Vec<f64>)> {
    let n = a.nodes.len();
    let mut residual = vec![0.; n];
    let mut dense = DMatrix::zeros(n, n);
    for i in 0..n {
        for k in a.offsets[i]..a.offsets[i + 1] {
            dense[(i, a.neighbors[k])] = f64::from(a.signs[k]);
        }
    }
    let eig = SymmetricEigen::try_new(dense.clone(), f64::EPSILON, 10000)
        .context("dense eigensolver did not converge")?;
    let index = eig.eigenvalues.imax();
    let theta = eig.eigenvalues[index];
    let mut x = eig.eigenvectors.column(index).as_slice().to_vec();
    orient(&mut x);
    if !valid_residual(a, theta, &x, &mut residual) {
        refine(&dense, theta, &mut x)?;
        orient(&mut x);
    }
    ensure!(
        valid_residual(a, theta, &x, &mut residual),
        "invalid dense eigenpair residual"
    );
    Ok((theta, x))
}

// A nearly converged eigenvalue may still have an inaccurate vector.
// Two shifted inverse iterations on the small dense matrix refine the vector.
fn refine(matrix: &DMatrix<f64>, theta: f64, x: &mut [f64]) -> Result<()> {
    let shift = theta + 1e-9 * theta.abs().max(1.);
    let mut shifted = matrix.clone();
    for i in 0..matrix.nrows() {
        shifted[(i, i)] -= shift;
    }
    let lu = shifted.lu();
    let mut v = nalgebra::DVector::from_column_slice(x);
    for _ in 0..2 {
        ensure!(lu.solve_mut(&mut v), "singular shifted eigenproblem");
        v.normalize_mut();
    }
    x.copy_from_slice(v.as_slice());
    Ok(())
}

fn orient(x: &mut [f64]) {
    let s = dot(x, x).sqrt();
    let imax = x
        .iter()
        .enumerate()
        .fold((0, 0.0f64), |acc, (i, val)| {
            if val.abs() > acc.1 {
                (i, val.abs())
            } else {
                acc
            }
        })
        .0;
    let s = if x[imax] < 0.0 { -s } else { s };
    x.iter_mut().for_each(|val| *val /= s);
}

fn valid_residual(a: &ActiveGraph, theta: f64, x: &[f64], w: &mut [f64]) -> bool {
    matvec(a, x, w);
    axpy(-theta, x, w);
    dot(w, w).sqrt() <= 1e-8 * theta.abs().max(1.0)
}

fn solve(a: &ActiveGraph, limit: usize) -> Result<(f64, Vec<f64>)> {
    let n = a.nodes.len();
    ensure!(n > 0, "empty graph");
    let m = n.min(BASIS);
    let keep = KEEP.min(m.saturating_sub(1));
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(0);
    let mut v = vec![0.0; n * (m + 1)];
    let mut u = vec![0.0; n * keep];
    let mut t = DMatrix::<f64>::zeros(m, m);
    let mut h = vec![0.0; m];
    let mut w = vec![0.0; n];
    // A constant start can be orthogonal to a balanced planted axis.
    for x in &mut v[..n] {
        *x = rng.gen_range(-0.5..0.5);
    }
    let norm = dot(&v[..n], &v[..n]).sqrt();
    for x in &mut v[..n] {
        *x /= norm;
    }
    let mut k = 0;
    for _ in 0..limit {
        let mut beta = 0.0;
        for j in k..m {
            let (head, tail) = v.split_at_mut((j + 1) * n);
            let next = &mut tail[..n];
            matvec(a, column(head, n, j), &mut w);
            beta = orthogonalize(head, n, j + 1, &mut w, &mut h);
            t[(j, j)] = h[j];
            if beta < BREAKDOWN && j + 1 < m {
                beta = 0.0;
                for _ in 0..8 {
                    w.iter_mut().for_each(|x| *x = rng.gen_range(-0.5..0.5));
                    if orthogonalize(head, n, j + 1, &mut w, &mut h) > BREAKDOWN {
                        break;
                    }
                }
                let s = dot(&w, &w).sqrt();
                ensure!(s > BREAKDOWN, "Lanczos basis exhausted");
                next.iter_mut().zip(&w).for_each(|(q, x)| *q = x / s);
            } else if beta > 0.0 {
                next.iter_mut().zip(&w).for_each(|(q, x)| *q = x / beta);
            } else {
                next.fill(0.0);
            }
            if j + 1 < m {
                t[(j, j + 1)] = beta;
                t[(j + 1, j)] = beta;
            }
        }
        let eig = SymmetricEigen::try_new(t.clone(), f64::EPSILON, 10000)
            .context("projected eigensolver did not converge")?;
        let mut order: Vec<usize> = (0..m).collect();
        order.sort_by(|&x, &y| eig.eigenvalues[y].total_cmp(&eig.eigenvalues[x]));
        let theta = eig.eigenvalues[order[0]];
        let residual = (beta * eig.eigenvectors[(m - 1, order[0])]).abs();
        if residual <= TOL * theta.abs().max(f64::EPSILON.powf(2.0 / 3.0)) || m == n {
            let mut y = eig.eigenvectors.column(order[0]).into_owned();
            if (&t * &y - theta * &y).norm() > TOL * theta.abs().max(1.) {
                refine(&t, theta, y.as_mut_slice())?;
            }
            let mut x = vec![0.0; n];
            for l in 0..m {
                axpy(y[l], column(&v, n, l), &mut x);
            }
            orient(&mut x);
            ensure!(
                valid_residual(a, theta, &x, &mut w),
                "invalid Lanczos eigenpair residual"
            );
            return Ok((theta, x));
        }
        u.fill(0.0);
        for r in rows(n) {
            for i in 0..keep {
                let ui = &mut u[i * n + r.start..i * n + r.end];
                for l in 0..m {
                    axpy(
                        eig.eigenvectors[(l, order[i])],
                        &v[l * n + r.start..l * n + r.end],
                        ui,
                    );
                }
            }
        }
        v[..n * keep].copy_from_slice(&u);
        v.copy_within(m * n..(m + 1) * n, keep * n);
        t.fill(0.0);
        for i in 0..keep {
            t[(i, i)] = eig.eigenvalues[order[i]];
            let s = beta * eig.eigenvectors[(m - 1, order[i])];
            t[(i, keep)] = s;
            t[(keep, i)] = s;
        }
        k = keep;
    }
    bail!("Lanczos did not converge in {limit} cycles")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn restarted_path_and_insufficient_budget() {
        let n = 200;
        let mut g = ActiveGraph {
            period: 0,
            nodes: (0..n as i64).collect(),
            neighbors: vec![],
            offsets: vec![0],
            signs: vec![1; 2 * (n - 1)],
        };
        for i in 0..n {
            if i > 0 {
                g.neighbors.push(i - 1);
            }
            if i + 1 < n {
                g.neighbors.push(i + 1);
            }
            g.offsets.push(g.neighbors.len());
        }
        assert!(solve(&g, 1).is_err());
        let (lambda, _) = leading_eigen(&g).unwrap();
        assert!((lambda - 2. * (std::f64::consts::PI / (n + 1) as f64).cos()).abs() < 1e-8);
    }
}

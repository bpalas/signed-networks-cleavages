//! Two-block PCD with a neutral label, alpha=1 and beta=1/n.
use crate::{graph::ActiveGraph, permutation::validate_order};
use anyhow::{Result, ensure};

#[derive(Debug)]
pub struct Search {
    pub labels: Vec<u8>,
    pub objective: f64,
    pub sweeps: usize,
}

/// Label 0 denotes neutral, labels 1 and 2 denote the two blocks.
/// The callback must fill the zero-based visit order for each sweep.
pub fn local_search(
    g: &ActiveGraph,
    initial: &[u8],
    mut next_order: impl FnMut(&mut [usize]) -> Result<()>,
) -> Result<Search> {
    let n = g.nodes.len();
    ensure!(
        n > 0 && initial.len() == n && initial.iter().all(|&x| x <= 2),
        "invalid initial labels"
    );
    let beta = 1. / n as f64;
    let mut labels = initial.to_vec();
    let mut sizes = [0usize; 3];
    let mut sums = vec![[0i64; 3]; n];
    let update = |sums: &mut [[i64; 3]], i: usize, c: usize, delta: i64| {
        if c != 0 {
            for k in g.offsets[i]..g.offsets[i + 1] {
                sums[g.neighbors[k]][c] += delta * i64::from(g.signs[k]);
            }
        }
    };
    for (i, &c) in initial.iter().enumerate() {
        sizes[c as usize] += 1;
        update(&mut sums, i, c as usize, 1);
    }
    let mut order = vec![0; n];
    let mut sweeps = 0;
    for _ in 0..50 {
        order.fill(usize::MAX);
        next_order(&mut order)?;
        validate_order(&order)?;
        sweeps += 1;
        let mut changed = false;
        for &i in &order {
            let old = labels[i] as usize;
            let mut gains = [0.; 3];
            let mut best = 0;
            for c in 1..=2 {
                let size = sizes[c] - usize::from(c == old);
                gains[c] = (sums[i][c] - sums[i][3 - c]) as f64 - beta * (2 * size + 1) as f64;
                if gains[c] > gains[best] {
                    best = c;
                }
            }
            if gains[best] > gains[old] + 1e-12 {
                update(&mut sums, i, old, -1);
                update(&mut sums, i, best, 1);
                sizes[old] -= 1;
                sizes[best] += 1;
                labels[i] = best as u8;
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    // Each assigned edge contributes at both endpoints.
    let double_score: i64 = labels
        .iter()
        .zip(sums)
        .map(|(&c, row)| match c {
            1 => row[1] - row[2],
            2 => row[2] - row[1],
            _ => 0,
        })
        .sum();
    let objective =
        double_score as f64 / 2. - beta * ((sizes[1] as f64).powi(2) + (sizes[2] as f64).powi(2));
    Ok(Search {
        labels,
        objective,
        sweeps,
    })
}

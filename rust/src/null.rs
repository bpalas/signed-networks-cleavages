//! Cl1 procedural null. The only parallel unit is a complete permutation.
use crate::{
    detector::detect,
    graph::ActiveGraph,
    permutation::permute_signs,
    stats::{Stats, antagonism_stats},
};
use anyhow::{Context, Result, ensure};
use rand::{RngCore, SeedableRng, seq::SliceRandom};
use rand_xoshiro::Xoshiro256PlusPlus;
use rayon::prelude::*;

pub const NAMES: [&str; 4] = ["pol_e", "cc_pos", "cc_neg", "assigned_share"];
pub const BATCH: usize = 50;
pub type Values = [f64; 4];

#[derive(Debug, PartialEq)]
pub struct Summary {
    pub obs: f64,
    pub mean: f64,
    pub sd: f64,
    pub p: f64,
    pub reps: usize,
}

pub fn summarize(obs: Values, draws: &[Values]) -> [Summary; 4] {
    std::array::from_fn(|i| {
        let obs = obs[i];
        let mut reps = 0;
        let mut hits = 0;
        let mut mean = 0.;
        let mut m2 = 0.;
        for x in draws.iter().map(|d| d[i]).filter(|x| !x.is_nan()) {
            reps += 1;
            hits += usize::from(x >= obs);
            let delta = x - mean;
            mean += delta / reps as f64;
            m2 += delta * (x - mean);
        }
        Summary {
            obs,
            reps,
            mean: if reps == 0 { f64::NAN } else { mean },
            sd: if reps < 2 {
                f64::NAN
            } else {
                (m2 / (reps - 1) as f64).sqrt()
            },
            p: if obs.is_nan() {
                f64::NAN
            } else {
                (hits + 1) as f64 / (reps + 1) as f64
            },
        }
    })
}

#[derive(Clone, Copy)]
pub struct Settings {
    pub reps: usize,
    pub h: usize,
    pub null_seed: u64,
    pub pcd_seed: u64,
}

pub struct Analysis {
    pub side: Vec<i8>,
    pub rows: [Summary; 4],
    pub executed: usize,
}

fn values(stats: Stats, n: usize) -> Values {
    [
        stats.pol_e,
        stats.cc_pos,
        stats.cc_neg,
        stats.assigned as f64 / n as f64,
    ]
}

pub(crate) fn sample(
    settings: Settings,
    obs: f64,
    draw: impl Fn(u64) -> Result<Values> + Sync,
) -> Result<Vec<Values>> {
    let mut hits = 0;
    batches(settings, draw, |block| {
        hits += block.iter().filter(|v| v[0] >= obs).count();
        hits >= settings.h
    })
}

pub(crate) fn batches<T: Send>(
    settings: Settings,
    draw: impl Fn(u64) -> Result<T> + Sync,
    mut stop: impl FnMut(&[T]) -> bool,
) -> Result<Vec<T>> {
    ensure!(settings.reps > 0, "at least one replicate required");
    let mut seeds = Xoshiro256PlusPlus::seed_from_u64(settings.null_seed);
    let mut draws = Vec::new();
    while draws.len() < settings.reps {
        let count = BATCH.min(settings.reps - draws.len());
        // Assign seeds before scheduling. Indexed collection preserves replica order.
        let batch: Vec<_> = (0..count).map(|_| seeds.next_u64()).collect();
        let results: Vec<_> = batch.into_par_iter().map(&draw).collect();
        for result in results {
            let row = result.with_context(|| format!("replicate {}", draws.len() + 1))?;
            draws.push(row);
        }
        if settings.h > 0 && stop(&draws[draws.len() - count..]) {
            break;
        }
    }
    Ok(draws)
}

pub fn analyze(g: &ActiveGraph, settings: Settings) -> Result<Analysis> {
    let n = g.nodes.len();
    let side = detect(g, settings.pcd_seed)?.side;
    let obs = values(antagonism_stats(g, &side)?, n);
    let draws = sample(settings, obs[0], |seed| {
        let mut order: Vec<_> = (0..g.signs.len() / 2).collect();
        order.shuffle(&mut Xoshiro256PlusPlus::seed_from_u64(seed));
        let b = permute_signs(g, &order)?;
        let x = detect(&b, settings.pcd_seed)?.side;
        Ok(values(antagonism_stats(&b, &x)?, n))
    })?;
    Ok(Analysis {
        side,
        rows: summarize(obs, &draws),
        executed: draws.len(),
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn batch_boundaries_and_ties() {
        for (reps, h, obs, expected) in [
            (49, 10, 1., 49),
            (50, 10, 1., 50),
            (51, 10, 1., 50),
            (51, 0, 1., 51),
            (51, 10, f64::NAN, 51),
            (51, 10, 2., 51),
            (101, 51, 1., 100),
        ] {
            let settings = Settings {
                reps,
                h,
                pcd_seed: 42,
                null_seed: 11,
            };
            assert_eq!(
                sample(settings, obs, |_| Ok([1.; 4])).unwrap().len(),
                expected
            );
        }
    }
    #[test]
    fn filters_missing_values_per_statistic() {
        let nan = f64::NAN;
        let r = summarize([nan, 1., 2., 1.], &[[0., nan, 2., 0.], [1., nan, nan, 2.]]);
        assert!(r[0].p.is_nan());
        assert_eq!(r[1].reps, 0);
        assert!(r[1].mean.is_nan() && r[1].sd.is_nan());
        assert_eq!(r[1].p, 1.);
        assert_eq!(r[2].reps, 1);
        assert!(r[2].sd.is_nan());
        assert_eq!(r[2].p, 1.);
        assert_eq!(r[3].p, 2. / 3.);
        assert_eq!(r[3].sd, 2f64.sqrt());
    }
}

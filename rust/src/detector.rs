use crate::{
    eigen::leading_eigen,
    graph::ActiveGraph,
    pcd::{Search, local_search},
};
use anyhow::{Result, ensure};
use rand::{Rng, SeedableRng, seq::SliceRandom};
use rand_xoshiro::Xoshiro256PlusPlus;

#[derive(Debug, PartialEq)]
pub struct Partition {
    pub side: Vec<i8>,
    pub objective: f64,
    /// Zero-based, with the spectral start at index 5.
    pub restart: usize,
}

/// Keep the PCD seed fixed across null graphs. Rust's stream is independent
/// of the permutation generator and does not reproduce Julia's hash seeds.
pub fn detect(g: &ActiveGraph, pcd_seed: u64) -> Result<Partition> {
    ensure!(
        g.eligible_for_cl1(),
        "Cl1 requires at least ten active nodes"
    );
    let (_, axis) = leading_eigen(g)?;
    let mut seeds = Xoshiro256PlusPlus::seed_from_u64(pcd_seed);
    let mut best: Option<(usize, Search)> = None;
    for restart in 0..=5 {
        let mut rng = Xoshiro256PlusPlus::from_rng(&mut seeds)?;
        let initial: Vec<u8> = if restart == 5 {
            axis.iter().map(|&x| if x >= 0. { 1 } else { 2 }).collect()
        } else {
            (0..axis.len()).map(|_| rng.gen_range(0..=2)).collect()
        };
        let candidate = local_search(g, &initial, |order| {
            for (i, x) in order.iter_mut().enumerate() {
                *x = i;
            }
            order.shuffle(&mut rng);
            Ok(())
        })?;
        if best
            .as_ref()
            .is_none_or(|(_, s)| candidate.objective > s.objective)
        {
            best = Some((restart, candidate));
        }
    }
    let (restart, winner) = best.unwrap();
    Ok(Partition {
        restart,
        objective: winner.objective,
        side: winner
            .labels
            .into_iter()
            .map(|c| [0, 1, -1][c as usize])
            .collect(),
    })
}

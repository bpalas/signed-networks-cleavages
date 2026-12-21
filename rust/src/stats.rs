use crate::graph::ActiveGraph;
use anyhow::{Result, ensure};

#[derive(Debug, PartialEq)]
pub struct Stats {
    pub assigned: usize,
    pub edges: usize,
    pub pol_e: f64,
    pub cc_pos: f64,
    pub cc_neg: f64,
}

/// Count each edge once and ignore neutral endpoints. Undefined ratios are NaN.
pub fn antagonism_stats(g: &ActiveGraph, side: &[i8]) -> Result<Stats> {
    ensure!(
        side.len() == g.nodes.len() && side.iter().all(|s| (-1..=1).contains(s)),
        "invalid sides"
    );
    let (mut ip, mut ineg, mut ep, mut en) = (0usize, 0usize, 0usize, 0usize);
    for (i, &s) in side.iter().enumerate() {
        if s == 0 {
            continue;
        }
        for k in g.offsets[i]..g.offsets[i + 1] {
            let j = g.neighbors[k];
            if j <= i || side[j] == 0 {
                continue;
            }
            match (s == side[j], g.signs[k] > 0) {
                (true, true) => ip += 1,
                (true, false) => ineg += 1,
                (false, true) => ep += 1,
                (false, false) => en += 1,
            }
        }
    }
    let edges = ip + ineg + ep + en;
    Ok(Stats {
        assigned: side.iter().filter(|&&s| s != 0).count(),
        edges,
        pol_e: ((ip + en) as f64 - (ineg + ep) as f64) / edges as f64,
        cc_pos: ip as f64 / (ip + ineg) as f64,
        cc_neg: en as f64 / (ep + en) as f64,
    })
}

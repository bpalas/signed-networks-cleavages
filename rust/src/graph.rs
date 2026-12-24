//! Period-local adjacency for the unweighted Cl1 detector.
use crate::input::{Edge, Network};
use std::collections::HashMap;

pub const MIN_CL1_NODES: usize = 10;

/// Symmetric CSR. Row and column indices refer to positions in `nodes`.
#[derive(Clone, Debug)]
pub struct ActiveGraph {
    pub period: i64,
    pub nodes: Vec<i64>,
    pub offsets: Vec<usize>,
    pub neighbors: Vec<usize>,
    pub signs: Vec<i8>,
}

impl Network {
    /// Build one period at a time, including those excluded from Cl1.
    pub fn graphs(&self) -> impl Iterator<Item = ActiveGraph> + '_ {
        self.periods()
            .iter()
            .map(|(&t, edges)| ActiveGraph::build(t, edges))
    }
}

impl ActiveGraph {
    pub fn eligible_for_cl1(&self) -> bool {
        self.nodes.len() >= MIN_CL1_NODES
    }

    pub(crate) fn build(period: i64, edges: &[Edge]) -> Self {
        // Index only observed nodes, even for sparse subsets of a large roster.
        let mut local = HashMap::new();
        for e in edges {
            local.insert(e.u, 0);
            local.insert(e.v, 0);
        }
        let mut nodes: Vec<_> = local.keys().copied().collect();
        nodes.sort_unstable();
        for (i, node) in nodes.iter().enumerate() {
            *local.get_mut(node).unwrap() = i;
        }
        let mut offsets = vec![0; nodes.len() + 1];
        for e in edges {
            offsets[local[&e.u] + 1] += 1;
            offsets[local[&e.v] + 1] += 1;
        }
        for i in 0..nodes.len() {
            offsets[i + 1] += offsets[i];
        }
        let mut next = offsets[..nodes.len()].to_vec();
        let mut neighbors = vec![0; 2 * edges.len()];
        let mut signs = vec![0; neighbors.len()];
        // Edges arrive sorted by (u,v), so smaller neighbors precede larger ones.
        for e in edges {
            let (u, v) = (local[&e.u], local[&e.v]);
            for (row, col) in [(u, v), (v, u)] {
                let k = next[row];
                neighbors[k] = col;
                signs[k] = e.sign;
                next[row] += 1;
            }
        }
        Self {
            period,
            nodes,
            offsets,
            neighbors,
            signs,
        }
    }
}

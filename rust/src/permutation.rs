use crate::graph::ActiveGraph;
use anyhow::{Result, ensure};

/// Julia enumerates upper-triangle CSC entries by (larger endpoint, smaller endpoint).
/// Each output edge i gets the original sign at order[i].
pub fn permute_signs(g: &ActiveGraph, order: &[usize]) -> Result<ActiveGraph> {
    let m = g.signs.len() / 2;
    ensure!(order.len() == m, "wrong permutation length");
    validate_order(order)?;
    let mut result = g.clone();
    let mut positions = Vec::with_capacity(m);
    let mut reverse = g.offsets.clone();
    for i in 0..g.nodes.len() {
        let mut k = g.offsets[i];
        while k < g.offsets[i + 1] && g.neighbors[k] < i {
            positions.push(k);
            k += 1;
        }
        // Remaining slots of row i are the mirrors of entries in later rows.
        reverse[i] = k;
    }
    for (&k, &src) in positions.iter().zip(order) {
        let j = g.neighbors[k];
        let sign = g.signs[positions[src]];
        result.signs[k] = sign;
        result.signs[reverse[j]] = sign;
        reverse[j] += 1;
    }
    Ok(result)
}

pub(crate) fn validate_order(order: &[usize]) -> Result<()> {
    let mut seen = vec![false; order.len()];
    for &i in order {
        ensure!(i < order.len() && !seen[i], "permutation must be bijective");
        seen[i] = true;
    }
    Ok(())
}

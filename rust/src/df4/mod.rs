//! DF4 companion analyses. Cl2 pools periods; Cl3 and Cl4 retain period identities.
mod annotations;
mod temporal;
use crate::{
    detector::detect,
    graph::ActiveGraph,
    input::Edge,
    null::{Settings, Summary, sample, summarize},
};
pub use annotations::Annotations;
use anyhow::Result;
use rand::{SeedableRng, seq::SliceRandom};
use rand_xoshiro::Xoshiro256PlusPlus as Rng;
use std::collections::BTreeMap;
pub use temporal::persistence;

pub struct Row {
    pub clause: &'static str,
    pub unit: String,
    pub statistic: &'static str,
    pub summary: Summary,
    pub null: &'static str,
    pub n: usize,
}

fn test(s: Settings, obs: f64, draw: impl Fn(&mut Rng) -> f64 + Sync) -> Result<Summary> {
    let draws = sample(s, obs, |seed| Ok([draw(&mut Rng::seed_from_u64(seed)); 4]))?;
    let [r, ..] = summarize([obs; 4], &draws);
    Ok(r)
}

fn concordance(side: &[i8], group: &[usize], k: usize) -> f64 {
    let mut counts = vec![[0usize; 2]; k];
    for (&x, &g) in side.iter().zip(group) {
        counts[g][usize::from(x > 0)] += 1;
    }
    let mut hits: usize = counts.iter().map(|c| c[0].max(c[1])).sum();
    // DF4 requires that both sides are used by the group-to-side mapping.
    if counts.iter().all(|c| c[0] > c[1]) || counts.iter().all(|c| c[0] <= c[1]) {
        hits -= counts.iter().map(|c| c[0].abs_diff(c[1])).min().unwrap();
    }
    hits as f64 / side.len() as f64
}

pub fn anchoring(
    groups: &annotations::Groups,
    g: &ActiveGraph,
    x: &[i8],
    min_group: usize,
    s: Settings,
) -> Result<Option<Row>> {
    let Some(labels) = groups.get(&g.period).or_else(|| groups.get(&-1)) else {
        return Ok(None);
    };
    let mut blocks: BTreeMap<&str, Vec<i8>> = BTreeMap::new();
    for (id, &side) in g.nodes.iter().zip(x) {
        if side != 0
            && let Some(name) = labels.get(id)
        {
            blocks.entry(name).or_default().push(side);
        }
    }
    blocks.retain(|_, v| v.len() >= min_group);
    let k = blocks.len();
    if k < 2 {
        return Ok(None);
    }
    let mut sides = Vec::new();
    let mut ids = Vec::new();
    for (i, v) in blocks.into_values().enumerate() {
        ids.extend(std::iter::repeat_n(i, v.len()));
        sides.extend(v);
    }
    let obs = concordance(&sides, &ids, k);
    let summary = test(Settings { null_seed: 13, ..s }, obs, |rng| {
        let mut b = ids.clone();
        b.shuffle(rng);
        concordance(&sides, &b, k)
    })?;
    Ok(Some(Row {
        clause: "cl4",
        unit: g.period.to_string(),
        statistic: "concordance",
        summary,
        null: "label_permutation",
        n: sides.len(),
    }))
}

fn pool<'a>(layers: impl Iterator<Item = &'a Vec<(i64, i64, f64)>>) -> Vec<Edge> {
    let mut sums = BTreeMap::new();
    for &(u, v, w) in layers.flatten() {
        *sums.entry((u, v)).or_insert(0.) += w;
    }
    sums.into_iter()
        .filter(|(_, w)| *w != 0.)
        .map(|((u, v), w)| Edge {
            u,
            v,
            sign: w.signum() as i8,
            weight: 1.,
        })
        .collect()
}

pub fn alignment(topics: &annotations::Topics, s: Settings) -> Result<Vec<Row>> {
    let mut rows = vec![];
    for (name, layer) in topics {
        let target = pool(std::iter::once(layer));
        if target.is_empty() {
            continue;
        }
        let train = pool(topics.iter().filter(|(t, _)| *t != name).map(|(_, v)| v));
        if !train.iter().any(|e| e.sign > 0) || !train.iter().any(|e| e.sign < 0) {
            continue;
        }
        let g = ActiveGraph::build(0, &train);
        if !g.eligible_for_cl1() {
            continue;
        }
        let x = detect(&g, s.pcd_seed)?.side;
        let signs: Vec<_> = target.iter().map(|e| e.sign).collect();
        let pairs: Vec<_> = target
            .iter()
            .map(|e| {
                g.nodes
                    .binary_search(&e.u)
                    .ok()
                    .zip(g.nodes.binary_search(&e.v).ok())
            })
            .collect();
        let score = |side: &[i8], values: &[i8]| {
            let mut hits = 0;
            let mut total = 0;
            for (pair, &sign) in pairs.iter().zip(values) {
                if let Some((u, v)) = pair {
                    let pred = side[*u] * side[*v];
                    if pred != 0 {
                        total += 1;
                        hits += usize::from(pred == sign);
                    }
                }
            }
            hits as f64 / total as f64
        };
        let obs = score(&x, &signs);
        let mixed = signs.iter().any(|v| *v != signs[0]);
        let summary = test(Settings { null_seed: 19, ..s }, obs, |rng| {
            if mixed {
                let mut y = signs.clone();
                y.shuffle(rng);
                score(&x, &y)
            } else {
                let mut y = x.clone();
                let mut assigned: Vec<_> = x.iter().copied().filter(|&v| v != 0).collect();
                assigned.shuffle(rng);
                for (dst, value) in y.iter_mut().filter(|v| **v != 0).zip(assigned) {
                    *dst = value;
                }
                score(&y, &signs)
            }
        })?;
        rows.push(Row {
            clause: "cl2",
            unit: name.clone(),
            statistic: "align",
            summary,
            null: if mixed {
                "sign_permutation"
            } else {
                "side_permutation"
            },
            n: target.len(),
        });
    }
    Ok(rows)
}

#[cfg(test)]
mod tests {
    use super::*;

    const SETTINGS: Settings = Settings {
        reps: 5,
        h: 0,
        null_seed: 11,
        pcd_seed: 42,
    };

    #[test]
    fn anchoring_excludes_neutrals_then_filters_small_groups() {
        let graph =
            crate::input::Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow")
                .unwrap()
                .graphs()
                .next()
                .unwrap();
        let fixed = graph
            .nodes
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, (i / 5).to_string()))
            .collect();
        let mut groups = BTreeMap::from([(-1, fixed)]);
        let mut sides = [1, 1, 1, 1, 1, -1, -1, -1, -1, -1];
        let row = anchoring(&groups, &graph, &sides, 5, SETTINGS)
            .unwrap()
            .unwrap();
        assert_eq!((row.n, row.summary.obs), (10, 1.));
        sides[0] = 0;
        assert!(
            anchoring(&groups, &graph, &sides, 5, SETTINGS)
                .unwrap()
                .is_none()
        );
        assert_eq!(
            anchoring(&groups, &graph, &sides, 4, SETTINGS)
                .unwrap()
                .unwrap()
                .n,
            9
        );
        groups.insert(0, BTreeMap::new());
        assert!(
            anchoring(&groups, &graph, &sides, 4, SETTINGS)
                .unwrap()
                .is_none()
        );
        assert_eq!(concordance(&[1, 1, 1, 1], &[0, 0, 0, 1], 2), 0.75);
    }

    #[test]
    fn alignment_pools_signed_weights_and_chooses_the_correct_null() {
        let signed: Vec<_> = (0..10)
            .flat_map(|i| {
                (i + 1..10).map(move |j| (i, j, if (i < 5) == (j < 5) { 1. } else { -1. }))
            })
            .collect();
        let mut topics =
            BTreeMap::from([("a".to_string(), signed.clone()), ("b".to_string(), signed)]);
        topics.insert(
            "c".into(),
            vec![(0, 1, 2.), (0, 1, -1.), (2, 3, 1.), (2, 3, -1.)],
        );
        let rows = alignment(&topics, SETTINGS).unwrap();
        assert_eq!(rows.len(), 3);
        assert_eq!(rows[0].null, "sign_permutation");
        assert_eq!((rows[2].null, rows[2].n), ("side_permutation", 1));
        assert!(rows.iter().all(|r| r.summary.obs == 1.));
        assert!(alignment(&BTreeMap::new(), SETTINGS).unwrap().is_empty());
    }
}

use super::{Rng, Row};
use crate::{
    eigen::leading_eigen,
    graph::ActiveGraph,
    null::{Settings, batches, summarize},
    permutation::permute_signs,
};
use anyhow::Result;
use rand::{SeedableRng, seq::SliceRandom};

struct Transition {
    start: usize,
    common: Vec<(usize, usize)>,
}

fn stability(a: &[f64], b: &[f64], common: &[(usize, usize)]) -> [f64; 2] {
    let n = common.len();
    let ma = common.iter().map(|&(i, _)| a[i]).sum::<f64>() / n as f64;
    let mb = common.iter().map(|&(_, j)| b[j]).sum::<f64>() / n as f64;
    let (mut aa, mut bb, mut ab) = (0., 0., 0.);
    let mut weights = Vec::with_capacity(n);
    for &(i, j) in common {
        let (x, y) = (a[i] - ma, b[j] - mb);
        aa += x * x;
        bb += y * y;
        ab += x * y;
        weights.push((a[i] * b[j]).abs());
    }
    let r = if aa.min(bb) < 1e-20 * (n - 1) as f64 {
        f64::NAN
    } else {
        (ab / (aa * bb).sqrt()).abs().min(1.)
    };
    weights.sort_unstable_by(f64::total_cmp);
    let median = (weights[(n - 1) / 2] + weights[n / 2]) / 2.;
    let (mut same, mut total) = (0usize, 0usize);
    for &(i, j) in common {
        if (a[i] * b[j]).abs() >= median {
            total += 1;
            same += usize::from(a[i].partial_cmp(&0.) == b[j].partial_cmp(&0.));
        }
    }
    [r, same.max(total - same) as f64 / total as f64]
}

pub fn persistence(graphs: &[ActiveGraph], s: Settings) -> Result<Vec<Row>> {
    let transitions: Vec<_> = graphs
        .windows(2)
        .enumerate()
        .filter_map(|(start, pair)| {
            let common: Vec<_> = pair[0]
                .nodes
                .iter()
                .enumerate()
                .filter_map(|(i, v)| pair[1].nodes.binary_search(v).ok().map(|j| (i, j)))
                .collect();
            (common.len() >= 5).then_some(Transition { start, common })
        })
        .collect();
    if transitions.is_empty() {
        return Ok(Vec::new());
    }
    let evaluate = |axes: Vec<Vec<f64>>| {
        transitions
            .iter()
            .map(|t| stability(&axes[t.start], &axes[t.start + 1], &t.common))
            .collect::<Vec<_>>()
    };
    let obs = evaluate(
        graphs
            .iter()
            .map(|g| leading_eigen(g).map(|(_, v)| v))
            .collect::<Result<_>>()?,
    );
    let mut hits = vec![[0usize; 2]; obs.len()];
    let draws = batches(
        Settings { null_seed: 17, ..s },
        |seed| {
            let mut rng = Rng::seed_from_u64(seed);
            let axes = graphs
                .iter()
                .map(|g| {
                    let mut order: Vec<_> = (0..g.signs.len() / 2).collect();
                    order.shuffle(&mut rng);
                    leading_eigen(&permute_signs(g, &order)?).map(|(_, v)| v)
                })
                .collect::<Result<_>>()?;
            Ok(evaluate(axes))
        },
        |block| {
            for draw in block {
                for ((hit, values), observed) in hits.iter_mut().zip(draw).zip(&obs) {
                    for j in 0..2 {
                        hit[j] += usize::from(values[j] >= observed[j]);
                    }
                }
            }
            hits.iter().all(|hit| hit[0] >= s.h || hit[1] >= s.h)
        },
    )?;
    let mut rows = vec![];
    for (i, t) in transitions.iter().enumerate() {
        let unit = format!("{}-{}", graphs[t.start].period, graphs[t.start + 1].period);
        let samples: Vec<_> = draws.iter().map(|d| [d[i][0], d[i][1], 0., 0.]).collect();
        let summaries = summarize([obs[i][0], obs[i][1], 0., 0.], &samples);
        for (statistic, summary) in ["r", "agreement"].into_iter().zip(summaries) {
            rows.push(Row {
                clause: "cl3",
                unit: unit.clone(),
                statistic,
                summary,
                null: "sign_permutation",
                n: t.common.len(),
            });
        }
    }
    Ok(rows)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn common_panel_sign_flip_and_zero_variance() {
        let pairs = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)];
        let scores = stability(
            &[-2., 1., 0., 1., 2.],
            &[99., 2., -1., 0., -1., -2.],
            &pairs,
        );
        assert_eq!(scores, [1., 1.]);
        let constant = stability(&[1.; 5], &[1.; 6], &pairs);
        assert!(constant[0].is_nan());
        assert_eq!(constant[1], 1.);
    }
}

#[cfg(test)]
mod transition_tests {
    use super::*;
    use crate::input::Network;

    #[test]
    fn common_nodes_and_global_stop() {
        let network =
            Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow").unwrap();
        let a = network.graphs().next().unwrap();
        let mut b = a.clone();
        b.period = 3;
        let settings = Settings {
            reps: 51,
            h: 10,
            pcd_seed: 42,
            null_seed: 11,
        };
        let rows = persistence(&[a.clone(), b.clone()], settings).unwrap();
        assert_eq!(rows.len(), 2);
        for row in rows {
            assert_eq!(row.unit, "0-3");
            assert_eq!(row.n, 10);
            assert!((row.summary.obs - 1.).abs() < 1e-10);
        }
        for node in &mut b.nodes[4..] {
            *node += 11;
        }
        assert!(persistence(&[a, b], settings).unwrap().is_empty());
    }
}

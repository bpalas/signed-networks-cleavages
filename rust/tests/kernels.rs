use serde_json::{Value, from_str, from_value};
use signed_cleavages::{
    detector::detect, eigen::leading_eigen, graph::ActiveGraph, input::Network, pcd::local_search,
    permutation::permute_signs, stats::antagonism_stats,
};

fn fixture() -> (ActiveGraph, Value) {
    let net = Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow").unwrap();
    let r = from_str(include_str!(
        "../../tests/rust_reference/golden/reference.json"
    ))
    .unwrap();
    (net.graphs().next().unwrap(), r)
}

fn check(g: &ActiveGraph, r: &Value) {
    let side: Vec<i8> = from_value(r["side"].clone()).unwrap();
    let stats = antagonism_stats(g, &side).unwrap();
    let e = &r["stats"];
    assert_eq!(e["assigned"], stats.assigned);
    assert_eq!(e["edges"], stats.edges);
    for (key, x) in [
        ("pol_e", stats.pol_e),
        ("cc_pos", stats.cc_pos),
        ("cc_neg", stats.cc_neg),
    ] {
        assert!((x - e[key].as_f64().unwrap()).abs() < 1e-12);
    }
}

#[test]
fn observed_neutral_and_missing_ratios() {
    let (g, r) = fixture();
    check(&g, &r);
    check(&g, &r["neutral"]);
    let s = antagonism_stats(&g, &[0; 10]).unwrap();
    assert!(s.pol_e.is_nan() && s.cc_pos.is_nan() && s.cc_neg.is_nan());
    assert!(antagonism_stats(&g, &[1; 10]).unwrap().cc_neg.is_nan());
    assert!(antagonism_stats(&g, &[2; 10]).is_err());
    assert!(antagonism_stats(&g, &[]).is_err());
}

#[test]
fn replay_all_permutations_with_julia_sides() {
    let (g, r) = fixture();
    let trace = r["trace"].as_array().unwrap();
    assert_eq!(trace.len(), 51);
    for row in trace {
        let order: Vec<usize> = from_value(row["permutation"].clone()).unwrap();
        let b = permute_signs(&g, &order).unwrap();
        assert_eq!(b.offsets, g.offsets);
        assert_eq!(b.neighbors, g.neighbors);
        assert_eq!(b.signs.iter().filter(|&&s| s < 0).count(), 50);
        for i in 0..10 {
            for k in b.offsets[i]..b.offsets[i + 1] {
                let j = b.neighbors[k];
                let start = b.offsets[j];
                let rev = b.neighbors[start..b.offsets[j + 1]]
                    .binary_search(&i)
                    .unwrap();
                assert_eq!(b.signs[k], b.signs[start + rev]);
            }
        }
        check(&b, row);
    }
    assert!(permute_signs(&g, &[0; 45]).is_err());
    assert!(permute_signs(&g, &[45; 45]).is_err());
    assert!(permute_signs(&g, &[]).is_err());
}

#[test]
fn replay_local_search() {
    let (g, r) = fixture();
    let p = &r["pcd"];
    let initial: Vec<u8> = from_value(p["initial"].clone()).unwrap();
    let orders: Vec<Vec<usize>> = from_value(p["orders"].clone()).unwrap();
    let mut steps = orders.iter();
    let s = local_search(&g, &initial, |o| {
        o.copy_from_slice(steps.next().unwrap());
        Ok(())
    })
    .unwrap();
    assert_eq!(s.sweeps, orders.len());
    assert_eq!(p["labels"], serde_json::json!(s.labels));
    assert!((s.objective - 40.).abs() < 1e-9);
    assert!(
        local_search(&g, &initial, |o| {
            o.fill(0);
            Ok(())
        })
        .is_err()
    );
}

#[test]
fn algebraic_not_largest_magnitude() {
    let (mut g, _) = fixture();
    // All-negative K10 has spectrum {-9, 1 (multiplicity 9)}.
    g.signs.fill(-1);
    let (lambda, u) = leading_eigen(&g).unwrap();
    assert!((lambda - 1.).abs() < 1e-8);
    assert!(u.iter().sum::<f64>().abs() < 1e-6);
}

#[test]
fn spectral_axis_and_integrated_detector() {
    let (g, r) = fixture();
    let side: Vec<i8> = from_value(r["side"].clone()).unwrap();
    let (lambda, u) = leading_eigen(&g).unwrap();
    assert!((lambda - 9.).abs() < 1e-8);
    let orientation = u[0].signum() * f64::from(side[0]);
    let error: f64 = u
        .iter()
        .zip(&side)
        .map(|(x, &s)| (x - orientation * f64::from(s) / 10f64.sqrt()).powi(2))
        .sum();
    assert!(error.sqrt() < 1e-6);
    let best = detect(&g, 42).unwrap();
    assert_eq!(best, detect(&g, 42).unwrap());
    assert_eq!(best.restart, 0);
    assert!(best.side == side || best.side.iter().zip(&side).all(|(x, y)| *x == -*y));
    assert_eq!(best.objective, 40.);
    let net = Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow").unwrap();
    assert!(detect(&net.graphs().nth(1).unwrap(), 42).is_err());
}

// Diagnostic only: independent random streams need not reach the same local optimum.
#[test]
fn independent_restarts_on_frozen_permutations() {
    let (g, r) = fixture();
    let mut same_side = 0;
    let mut same_score = 0;
    let mut diff = 0.;
    for row in r["trace"].as_array().unwrap() {
        let order: Vec<usize> = from_value(row["permutation"].clone()).unwrap();
        let b = permute_signs(&g, &order).unwrap();
        let partition = detect(&b, 42).unwrap();
        let reference: Vec<i8> = from_value(row["side"].clone()).unwrap();
        if [1, -1].iter().any(|&s| {
            partition
                .side
                .iter()
                .zip(&reference)
                .all(|(&x, &y)| x == s * y)
        }) {
            same_side += 1;
        }
        let stats = antagonism_stats(&b, &partition.side).unwrap();
        let delta = stats.pol_e - row["stats"]["pol_e"].as_f64().unwrap();
        diff += delta;
        if delta.abs() < 1e-12 {
            same_score += 1;
        }
        let pos = partition.side.iter().filter(|&&s| s == 1).count();
        let neg = stats.assigned - pos;
        let expected = stats.pol_e * stats.edges as f64 - (pos * pos + neg * neg) as f64 / 10.;
        assert!((partition.objective - expected).abs() < 1e-9);
    }
    eprintln!(
        "same partition: {same_side}/51, same pol_e: {same_score}/51, mean Rust - Julia: {:.6}",
        diff / 51.
    );
}

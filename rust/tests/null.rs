use serde_json::Value;
use signed_cleavages::null::{NAMES, Values, summarize};

fn values(x: &Value) -> Values {
    let s = &x["stats"];
    [
        s["pol_e"].as_f64().unwrap(),
        s["cc_pos"].as_f64().unwrap(),
        s["cc_neg"].as_f64().unwrap(),
        s["assigned"].as_f64().unwrap() / 10.,
    ]
}

#[test]
fn reproduce_julia_csv_from_frozen_trace() {
    let r: Value = serde_json::from_str(include_str!(
        "../../tests/rust_reference/golden/reference.json"
    ))
    .unwrap();
    let draws: Vec<_> = r["trace"].as_array().unwrap().iter().map(values).collect();
    let rows = summarize(values(&r), &draws);
    let expected = include_str!("../../tests/rust_reference/golden/cl1.csv");
    let mut lines = expected.lines().skip(1);
    for (name, row) in NAMES.iter().zip(rows) {
        let line = format!(
            "cl1-small,cl1,0,{name},{:.5},{:.5},{:.5},{:.5},sign_permutation_pcd,{},10",
            row.obs, row.mean, row.sd, row.p, row.reps
        );
        assert_eq!(lines.next().unwrap(), line);
    }
    assert_eq!(lines.next(), None);
}

#[test]
fn regression_on_permutations_with_inaccurate_eigenvectors() {
    check_permutation("planted-100", 16);
    check_permutation("random-150", 358);
}

fn check_permutation(name: &str, rep: usize) {
    use rand::{RngCore, SeedableRng, seq::SliceRandom};
    use rand_xoshiro::Xoshiro256PlusPlus;
    use signed_cleavages::{eigen::leading_eigen, input::Network, permutation::permute_signs};
    let net = Network::open(format!("../tests/parity/graphs/{name}.edges.arrow")).unwrap();
    let graph = net.graphs().next().unwrap();
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(11);
    let seed = (0..rep).map(|_| rng.next_u64()).last().unwrap();
    let mut order: Vec<_> = (0..graph.signs.len() / 2).collect();
    order.shuffle(&mut Xoshiro256PlusPlus::seed_from_u64(seed));
    let b = permute_signs(&graph, &order).unwrap();
    let (lambda, x) = leading_eigen(&b).unwrap();
    if name == "planted-100" {
        assert!((lambda - 7.880318571836).abs() < 1e-8);
    }
    let residual: f64 = b
        .offsets
        .windows(2)
        .enumerate()
        .map(|(i, row)| {
            let ax: f64 = (row[0]..row[1])
                .map(|k| f64::from(b.signs[k]) * x[b.neighbors[k]])
                .sum();
            (ax - lambda * x[i]).powi(2)
        })
        .sum();
    assert!(residual.sqrt() < 1e-8 * lambda);
}

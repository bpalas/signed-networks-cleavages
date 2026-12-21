use signed_cleavages::input::Network;

#[test]
fn matches_julia_active_panels_and_cl1_cutoff() {
    let net = Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow").unwrap();
    let reference: serde_json::Value = serde_json::from_str(include_str!(
        "../../tests/rust_reference/golden/reference.json"
    ))
    .unwrap();
    let graphs: Vec<_> = net.graphs().collect();
    assert_eq!(graphs.len(), 2);
    for (i, g) in graphs.iter().enumerate() {
        assert_eq!(g.period, i as i64);
        assert_eq!(reference["active"][i], serde_json::json!(g.nodes));
        assert!(!g.nodes.contains(&3));
        assert_eq!(g.eligible_for_cl1(), i == 0);
        assert_eq!(g.neighbors.len(), [90, 72][i]);
        assert_eq!(g.signs.len(), g.neighbors.len());
        assert_eq!(g.offsets.len(), g.nodes.len() + 1);
        assert_eq!(g.offsets[0], 0);
        assert_eq!(g.offsets.last(), Some(&g.neighbors.len()));
        for row in g.offsets.windows(2) {
            assert!(g.neighbors[row[0]..row[1]].is_sorted());
        }
        for edge in &net.periods()[&g.period] {
            for (from, to) in [(edge.u, edge.v), (edge.v, edge.u)] {
                let row = g.nodes.binary_search(&from).unwrap();
                let col = g.nodes.binary_search(&to).unwrap();
                let start = g.offsets[row];
                let pos = g.neighbors[start..g.offsets[row + 1]]
                    .binary_search(&col)
                    .unwrap();
                assert_eq!(g.signs[start + pos], edge.sign);
            }
        }
    }
}

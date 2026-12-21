use arrow_array::{ArrayRef, Float64Array, Int8Array, Int64Array, RecordBatch};
use arrow_ipc::writer::FileWriter;
use arrow_schema::Schema;
use signed_cleavages::input::Network;
use std::{collections::HashMap, io::Cursor, sync::Arc};

#[test]
fn julia_fixture() {
    let net = Network::open("../tests/rust_reference/golden/cl1-small.edges.arrow").unwrap();
    assert_eq!(net.network_id, "cl1-small");
    assert_eq!(net.n_nodes, 11);
    assert_eq!(net.periods()[&0].len(), 45);
    assert_eq!(net.periods()[&1].len(), 36);
    assert_eq!(net.periods()[&0][0].sign, 1);
    assert_eq!(net.periods()[&1][0].sign, -1);
    assert_eq!(net.periods()[&0][1].weight, 2.);
}

fn edge(u: i64, v: i64, sign: i8, weight: f64, t: i64) -> RecordBatch {
    RecordBatch::try_from_iter([
        ("t", Arc::new(Int64Array::from(vec![t])) as ArrayRef),
        ("u", Arc::new(Int64Array::from(vec![u]))),
        ("v", Arc::new(Int64Array::from(vec![v]))),
        ("sign", Arc::new(Int8Array::from(vec![sign]))),
        ("weight", Arc::new(Float64Array::from(vec![weight]))),
    ])
    .unwrap()
}

fn read(batches: &[RecordBatch], omit: &str) -> anyhow::Result<Network> {
    let mut meta: HashMap<String, String> =
        ["network_id", "domain", "source", "builder", "n_nodes"]
            .into_iter()
            .map(|k| (k.to_string(), "3".to_string()))
            .collect();
    meta.remove(omit);
    let schema = Schema::new_with_metadata(batches[0].schema().fields().clone(), meta);
    let mut buf = Vec::new();
    {
        let mut writer = FileWriter::try_new(&mut buf, &schema)?;
        for b in batches {
            writer.write(b)?;
        }
        writer.finish()?;
    }
    Network::read(Cursor::new(buf))
}

#[test]
fn duplicate_check_spans_batches_but_not_periods() {
    let first = edge(0, 1, 1, 1., 0);
    let net = read(&[first.clone(), edge(0, 1, -1, 1., 1)], "").unwrap();
    assert_eq!(net.periods().len(), 2);
    assert!(
        read(&[first, edge(0, 1, -1, 2., 0)], "")
            .unwrap_err()
            .to_string()
            .contains("duplicate")
    );
}

#[test]
fn rejects_invalid_values() {
    for (u, v) in [(-1, 1), (1, 1), (2, 1), (0, 3)] {
        assert!(read(&[edge(u, v, 1, 1., 0)], "").is_err());
    }
    for s in [-2, 0, 2] {
        assert!(read(&[edge(0, 1, s, 1., 0)], "").is_err());
    }
    for w in [-1., 0., f64::INFINITY, f64::NAN] {
        assert!(read(&[edge(0, 1, 1, w, 0)], "").is_err());
    }
}

#[test]
fn rejects_missing_metadata_null_wrong_type_and_empty_input() {
    let good = edge(0, 1, 1, 1., 0);
    for key in ["network_id", "domain", "source", "builder", "n_nodes"] {
        assert!(
            read(std::slice::from_ref(&good), key)
                .unwrap_err()
                .to_string()
                .contains(key)
        );
    }
    assert!(read(&[good.slice(0, 0)], "").is_err());
    for (bad, reason) in [
        (Arc::new(Int8Array::from(vec![None])) as ArrayRef, "null"),
        (Arc::new(Int64Array::from(vec![1])), "invalid type"),
    ] {
        let batch = RecordBatch::try_from_iter(
            ["t", "u", "v", "sign", "weight"]
                .into_iter()
                .enumerate()
                .map(|(i, k)| {
                    (
                        k,
                        if k == "sign" {
                            bad.clone()
                        } else {
                            good.column(i).clone()
                        },
                    )
                }),
        )
        .unwrap();
        assert!(read(&[batch], "").unwrap_err().to_string().contains(reason));
    }
}

#[test]
fn sparse_unordered_batches_have_sorted_rows_and_symmetric_signs() {
    let net = read(
        &[
            edge(1, 2, -1, 7., 4),
            edge(0, 1, 1, 0.5, 4),
            edge(0, 2, -1, 1., 2),
        ],
        "",
    )
    .unwrap();
    let mut graphs = net.graphs();
    let first = graphs.next().unwrap();
    assert_eq!(first.period, 2);
    assert_eq!(first.nodes, [0, 2]);
    assert_eq!(first.neighbors, [1, 0]);
    let second = graphs.next().unwrap();
    assert_eq!(second.period, 4);
    assert_eq!(second.offsets, [0, 1, 3, 4]);
    assert_eq!(second.neighbors, [1, 0, 2, 1]);
    assert_eq!(second.signs, [1, 1, -1, -1]);
}

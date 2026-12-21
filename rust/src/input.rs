//! Read the Arrow IPC file defined in shared/schema.md.
use anyhow::{Context, Result, ensure};
use arrow_array::{Array, Float64Array, Int8Array, Int64Array};
use arrow_ipc::reader::FileReader;
use arrow_schema::DataType;
use std::{
    collections::BTreeMap,
    fs::File,
    io::{Read, Seek},
    path::Path,
};

#[derive(Debug)]
pub struct Edge {
    pub u: i64,
    pub v: i64,
    pub sign: i8,
    pub weight: f64,
}

#[derive(Debug)]
pub struct Network {
    pub network_id: String,
    pub n_nodes: i64,
    // Sorted by (u,v) within each period, including periods below the Cl1 cutoff.
    pub(crate) periods: BTreeMap<i64, Vec<Edge>>,
}

impl Network {
    pub fn periods(&self) -> &BTreeMap<i64, Vec<Edge>> {
        &self.periods
    }

    pub fn open(path: impl AsRef<Path>) -> Result<Self> {
        let path = path.as_ref();
        File::open(path)
            .map_err(anyhow::Error::from)
            .and_then(Self::read)
            .with_context(|| format!("reading {}", path.display()))
    }

    pub fn read(source: impl Read + Seek) -> Result<Self> {
        let reader = FileReader::try_new(source, None)?;
        let schema = reader.schema();
        let meta = schema.metadata();
        for key in ["network_id", "domain", "source", "builder", "n_nodes"] {
            ensure!(
                meta.get(key).is_some_and(|s| !s.trim().is_empty()),
                "missing metadata: {key}"
            );
        }
        let n_nodes: i64 = meta["n_nodes"].parse().context("invalid n_nodes")?;
        ensure!(n_nodes > 0, "invalid n_nodes");
        let fields = [
            ("u", DataType::Int64),
            ("v", DataType::Int64),
            ("sign", DataType::Int8),
            ("weight", DataType::Float64),
            ("t", DataType::Int64),
        ];
        ensure!(
            schema.fields().len() == fields.len(),
            "expected five edge columns"
        );
        for (name, ty) in &fields {
            ensure!(
                schema.field_with_name(name)?.data_type() == ty,
                "invalid type for {name}"
            );
        }
        let mut periods: BTreeMap<i64, Vec<Edge>> = BTreeMap::new();
        for (batch_id, batch) in reader.enumerate() {
            let batch = batch?;
            for (field, column) in schema.fields().iter().zip(batch.columns()) {
                ensure!(
                    column.null_count() == 0,
                    "null in {} in batch {batch_id}",
                    field.name()
                );
            }
            let col = |name| batch.column_by_name(name).unwrap().as_any();
            // Names and primitive types were checked against the IPC schema above.
            let u = col("u").downcast_ref::<Int64Array>().unwrap();
            let v = col("v").downcast_ref::<Int64Array>().unwrap();
            let sign = col("sign").downcast_ref::<Int8Array>().unwrap();
            let weight = col("weight").downcast_ref::<Float64Array>().unwrap();
            let t = col("t").downcast_ref::<Int64Array>().unwrap();
            for i in 0..batch.num_rows() {
                let (u, v, sign, weight) = (u.value(i), v.value(i), sign.value(i), weight.value(i));
                ensure!(
                    0 <= u && u < v && v < n_nodes,
                    "invalid pair ({u},{v}) at batch {batch_id}, row {i}"
                );
                ensure!(
                    matches!(sign, -1 | 1),
                    "invalid sign at batch {batch_id}, row {i}"
                );
                ensure!(
                    weight.is_finite() && weight > 0.,
                    "invalid weight at batch {batch_id}, row {i}"
                );
                periods
                    .entry(t.value(i))
                    .or_default()
                    .push(Edge { u, v, sign, weight });
            }
        }
        ensure!(!periods.is_empty(), "network has no edges");
        for (t, edges) in &mut periods {
            edges.sort_unstable_by_key(|e| (e.u, e.v));
            ensure!(
                !edges
                    .windows(2)
                    .any(|w| (w[0].u, w[0].v) == (w[1].u, w[1].v)),
                "duplicate edge in period {t}"
            );
        }
        Ok(Self {
            network_id: meta["network_id"].clone(),
            n_nodes,
            periods,
        })
    }
}

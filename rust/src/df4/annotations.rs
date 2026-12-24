use anyhow::{Context, Result, ensure};
use arrow_array::{Array, Float64Array, Int8Array, Int64Array, RecordBatch, StringArray};
use arrow_ipc::reader::FileReader;
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, HashSet},
    fs::File,
    io,
    path::Path,
};

pub type Groups = BTreeMap<i64, BTreeMap<i64, String>>;
pub type Topics = BTreeMap<String, Vec<(i64, i64, f64)>>;

#[derive(Default)]
pub struct Annotations {
    pub groups: Groups,
    pub topics: Topics,
    pub sources: Vec<Value>,
}

fn col<'a, T: 'static>(b: &'a RecordBatch, key: &str) -> Result<&'a T> {
    let a = b
        .column_by_name(key)
        .with_context(|| format!("missing column {key}"))?;
    ensure!(a.null_count() == 0, "null {key}");
    a.as_any()
        .downcast_ref()
        .with_context(|| format!("bad type for {key}"))
}

impl Annotations {
    pub fn read(path: &Path, n: i64) -> Result<Self> {
        let base = path
            .file_name()
            .and_then(|s| s.to_str())
            .and_then(|s| s.strip_suffix(".edges.arrow"))
            .context("DF4 input must end in .edges.arrow")?;
        let mut annotations = Self::default();
        for kind in ["groups", "topics"] {
            let companion = path.with_file_name(format!("{base}.{kind}.arrow"));
            if !companion.try_exists()? {
                continue;
            }
            annotations
                .load(&companion, kind, n)
                .with_context(|| format!("reading {}", companion.display()))?;
        }
        Ok(annotations)
    }

    fn load(&mut self, path: &Path, kind: &str, n: i64) -> Result<()> {
        let mut file = File::open(path)?;
        let mut hash = Sha256::new();
        io::copy(&mut file, &mut hash)?;
        self.sources
            .push(json!({"path":path,"sha256":format!("{:x}",hash.finalize())}));
        let mut seen = HashSet::new();
        for b in FileReader::try_new(file, None)? {
            let b = b?;
            let t = col::<Int64Array>(&b, "t")?;
            if kind == "groups" {
                let nodes = col::<Int64Array>(&b, "node")?;
                let names = col::<StringArray>(&b, "group")?;
                for i in 0..b.num_rows() {
                    let node = nodes.value(i);
                    ensure!((0..n).contains(&node), "invalid group node");
                    ensure!(
                        self.groups
                            .entry(t.value(i))
                            .or_default()
                            .insert(node, names.value(i).into())
                            .is_none(),
                        "duplicate node group"
                    );
                }
            } else {
                let u = col::<Int64Array>(&b, "u")?;
                let v = col::<Int64Array>(&b, "v")?;
                let sign = col::<Int8Array>(&b, "sign")?;
                let w = col::<Float64Array>(&b, "weight")?;
                let topic = col::<StringArray>(&b, "topic")?;
                for i in 0..b.num_rows() {
                    let (a, b, s, weight, name) = (
                        u.value(i),
                        v.value(i),
                        sign.value(i),
                        w.value(i),
                        topic.value(i),
                    );
                    ensure!(
                        0 <= a
                            && a < b
                            && b < n
                            && matches!(s, -1 | 1)
                            && weight.is_finite()
                            && weight > 0.,
                        "invalid topic edge"
                    );
                    ensure!(
                        seen.insert((a, b, t.value(i), name.to_owned())),
                        "duplicate topic edge"
                    );
                    self.topics
                        .entry(name.into())
                        .or_default()
                        .push((a, b, weight * f64::from(s)));
                }
            }
        }
        Ok(())
    }
}

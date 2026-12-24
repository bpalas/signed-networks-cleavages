use arrow_array::{ArrayRef, Float64Array, Int8Array, Int64Array, RecordBatch, StringArray};
use arrow_ipc::writer::FileWriter;
use std::{fs::File, path::Path, process::Command, sync::Arc};

fn write(path: &Path, batch: RecordBatch) {
    let mut writer = FileWriter::try_new(File::create(path).unwrap(), &batch.schema()).unwrap();
    writer.write(&batch).unwrap();
    writer.finish().unwrap();
}

#[test]
fn optional_companions_and_atomic_failure() {
    let root = tempfile::tempdir().unwrap();
    let dir = root.path();
    let input = dir.join("small.edges.arrow");
    std::fs::copy(
        "../tests/rust_reference/golden/cl1-small.edges.arrow",
        &input,
    )
    .unwrap();
    let run = |name: &str| {
        Command::new(env!("CARGO_BIN_EXE_signed-cleavages"))
            .args(["df4", "--reps", "3", "--perm-reps", "7", "--input"])
            .arg(&input)
            .arg("--out-dir")
            .arg(dir.join(name))
            .output()
            .unwrap()
    };
    assert!(run("bare").status.success());
    let bare = std::fs::read_to_string(dir.join("bare/df4.csv")).unwrap();
    assert_eq!(bare.lines().count(), 5);
    let nodes: Vec<i64> = (0..11).filter(|&i| i != 3).collect();
    let groups = RecordBatch::try_from_iter([
        (
            "node",
            Arc::new(Int64Array::from(nodes.clone())) as ArrayRef,
        ),
        ("t", Arc::new(Int64Array::from(vec![-1; 10]))),
        (
            "group",
            Arc::new(StringArray::from(vec![
                "a", "a", "a", "a", "a", "b", "b", "b", "b", "b",
            ])),
        ),
    ])
    .unwrap();
    write(&dir.join("small.groups.arrow"), groups);
    let mut u = vec![];
    let mut v = vec![];
    let mut signs = vec![];
    let mut names = vec![];
    for topic in ["a", "b"] {
        for i in 0..10 {
            for j in i + 1..10 {
                u.push(nodes[i]);
                v.push(nodes[j]);
                signs.push(if (i < 5) == (j < 5) { 1i8 } else { -1 });
                names.push(topic);
            }
        }
    }
    let topics = RecordBatch::try_from_iter([
        ("u", Arc::new(Int64Array::from(u)) as ArrayRef),
        ("v", Arc::new(Int64Array::from(v))),
        ("sign", Arc::new(Int8Array::from(signs))),
        ("weight", Arc::new(Float64Array::from(vec![1.; 90]))),
        ("t", Arc::new(Int64Array::from(vec![0; 90]))),
        ("topic", Arc::new(StringArray::from(names))),
    ])
    .unwrap();
    write(&dir.join("small.topics.arrow"), topics);
    let output = run("full");
    assert!(
        output.status.success(),
        "{:?}",
        String::from_utf8_lossy(&output.stderr)
    );
    let full = std::fs::read_to_string(dir.join("full/df4.csv")).unwrap();
    assert!(full.starts_with(&bare));
    assert_eq!(full.lines().count(), 8);
    assert!(full.contains("cl4,0,concordance,1.00000,"));
    assert!(full.contains("cl2,a,align,1.00000,"));
    assert!(full.contains("cl2,b,align,1.00000,"));
    std::fs::write(dir.join("small.groups.arrow"), "corrupt").unwrap();
    assert!(!run("invalid").status.success());
    assert!(!dir.join("invalid").exists());
}

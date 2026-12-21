use std::process::Command;

#[test]
fn version() {
    let output = Command::new(env!("CARGO_BIN_EXE_signed-cleavages"))
        .arg("--version")
        .output()
        .unwrap();
    assert!(output.status.success());
    assert_eq!(
        String::from_utf8(output.stdout).unwrap(),
        format!("signed-cleavages {}\n", env!("CARGO_PKG_VERSION"))
    );
}

#[test]
fn rejects_missing_unknown_or_extra_arguments() {
    for args in [vec![], vec!["--unknown"], vec!["--version", "extra"]] {
        let output = Command::new(env!("CARGO_BIN_EXE_signed-cleavages"))
            .args(args)
            .output()
            .unwrap();
        assert_eq!(output.status.code(), Some(2));
        assert!(!output.stderr.is_empty());
    }
}

use arrow_array::Int64Array;
use arrow_ipc::reader::FileReader;
use std::{fs, path::Path};
const INPUT: &str = "../tests/rust_reference/golden/cl1-small.edges.arrow";

fn command(out: &Path) -> Command {
    let mut cmd = Command::new(env!("CARGO_BIN_EXE_signed-cleavages"));
    cmd.args([
        "cl1",
        "--input",
        INPUT,
        "--reps",
        "51",
        "--seq-h",
        "10",
        "--out-dir",
    ])
    .arg(out);
    cmd
}

#[test]
fn stable_across_threads_and_skips_small_period() {
    let root = tempfile::tempdir().unwrap();
    for threads in ["1", "2"] {
        let path = root.path().join(threads);
        let output = command(&path)
            .args(["--threads", threads])
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "{:?}",
            String::from_utf8_lossy(&output.stderr)
        );
        let m: serde_json::Value =
            serde_json::from_slice(&fs::read(path.join("run.json")).unwrap()).unwrap();
        assert_eq!(m["threads"], threads.parse::<usize>().unwrap());
        assert_eq!(m["periods"][0]["executed"], 51);
        assert_eq!(m["periods"][1]["excluded"], "fewer_than_10_active");
        assert_eq!(m["periods"][1]["executed"], 0);
        let data = fs::read_to_string(path.join("cl1.csv")).unwrap();
        assert_eq!(data.lines().count(), 5);
        assert!(
            data.lines()
                .skip(1)
                .all(|row| row.starts_with("cl1-small,cl1,0,"))
        );
        let bytes = fs::read(path.join("sides.arrow")).unwrap();
        assert_eq!(&bytes[8..12], &[255; 4]); // IPC continuation marker for Arrow.jl
        let mut reader =
            FileReader::try_new(fs::File::open(path.join("sides.arrow")).unwrap(), None).unwrap();
        let b = reader.next().unwrap().unwrap();
        assert!(reader.next().is_none());
        assert_eq!(
            b.column(2)
                .as_any()
                .downcast_ref::<Int64Array>()
                .unwrap()
                .values()
                .as_ref(),
            &[0, 1, 2, 4, 5, 6, 7, 8, 9, 10]
        );
    }
    for name in ["cl1.csv", "sides.arrow"] {
        assert_eq!(
            fs::read(root.path().join("1").join(name)).unwrap(),
            fs::read(root.path().join("2").join(name)).unwrap()
        );
    }
}

#[test]
fn failures_leave_no_outputs_or_overwrites() {
    let root = tempfile::tempdir().unwrap();
    let out = root.path().join("cl1");
    for args in [
        ["--input", INPUT],
        ["--input", "missing.arrow"],
        ["--threads", "0"],
    ] {
        assert!(!command(&out).args(args).output().unwrap().status.success());
        assert_eq!(root.path().read_dir().unwrap().count(), 0);
    }
    fs::create_dir(&out).unwrap();
    assert!(!command(&out).output().unwrap().status.success());
    assert_eq!(out.read_dir().unwrap().count(), 0);
}

use anyhow::{Context, Result, ensure};
use arrow_array::{Int8Array, Int64Array, RecordBatch, StringArray};
use arrow_ipc::{
    MetadataVersion,
    writer::{FileWriter, IpcWriteOptions},
};
use arrow_schema::{DataType, Field, Schema};
use clap::{Parser, Subcommand};
use serde_json::json;
use sha2::{Digest, Sha256};
use signed_cleavages::{
    input::Network,
    null::{self, Settings},
};
use std::{
    collections::HashSet,
    env,
    fs::{self, File},
    io,
    num::NonZeroUsize,
    path::{Path, PathBuf},
    sync::Arc,
    time::Instant,
};

#[derive(Parser)]
struct Cli {
    #[command(subcommand)]
    cmd: Commands,
}

#[derive(Subcommand)]
enum Commands {
    /// Run the Cl1 sign-permutation null for each eligible period.
    Cl1 {
        #[arg(long, required = true)]
        input: Vec<PathBuf>,
        #[arg(long)]
        out_dir: PathBuf,
        #[arg(long, default_value = "1000")]
        reps: NonZeroUsize,
        #[arg(long, default_value_t = 0)]
        seq_h: usize,
        #[arg(long, default_value_t = 11)]
        null_seed: u64,
        #[arg(long, default_value_t = 42)]
        pcd_seed: u64,
        #[arg(long, default_value = "1")]
        threads: NonZeroUsize,
    },
}

fn main() -> Result<()> {
    if env::args_os().skip(1).eq(["--version"]) {
        println!("signed-cleavages {}", env!("CARGO_PKG_VERSION"));
        return Ok(());
    }
    let Commands::Cl1 {
        input,
        out_dir,
        reps,
        seq_h,
        null_seed,
        pcd_seed,
        threads,
    } = Cli::parse().cmd;
    let settings = Settings {
        reps: reps.get(),
        h: seq_h,
        null_seed,
        pcd_seed,
    };
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(threads.get())
        .build()?;
    pool.install(|| run(&input, &out_dir, settings))
}

fn peak_kib() -> Option<u64> {
    fs::read_to_string("/proc/self/status")
        .ok()?
        .lines()
        .find_map(|s| s.strip_prefix("VmHWM:"))?
        .split_whitespace()
        .next()?
        .parse()
        .ok()
}

fn run(inputs: &[PathBuf], out: &Path, s: Settings) -> Result<()> {
    let start = Instant::now();
    ensure!(!out.try_exists()?, "destination exists: {}", out.display());
    let parent = out
        .parent()
        .filter(|p| !p.as_os_str().is_empty())
        .unwrap_or(Path::new("."));
    fs::create_dir_all(parent)?;
    let tmp = tempfile::Builder::new()
        .prefix(".cl1-")
        .tempdir_in(parent)?;
    let mut csv = csv::Writer::from_path(tmp.path().join("cl1.csv"))?;
    csv.write_record([
        "network_id",
        "clause",
        "unit",
        "statistic",
        "obs",
        "null_mean",
        "null_sd",
        "p",
        "null",
        "reps",
        "n",
    ])?;
    let schema = Arc::new(Schema::new(vec![
        Field::new("network_id", DataType::Utf8, false),
        Field::new("t", DataType::Int64, false),
        Field::new("node", DataType::Int64, false),
        Field::new("side", DataType::Int8, false),
    ]));
    // Arrow.jl expects the first IPC message immediately after the 8-byte file header.
    let options = IpcWriteOptions::try_new(8, false, MetadataVersion::V5)?;
    let mut sides = FileWriter::try_new_with_options(
        File::create(tmp.path().join("sides.arrow"))?,
        &schema,
        options,
    )?;
    let mut ids = HashSet::new();
    let mut sources = Vec::new();
    let mut periods = Vec::new();
    for path in inputs {
        let mut hash = Sha256::new();
        let mut file = File::open(path).with_context(|| format!("opening {}", path.display()))?;
        io::copy(&mut file, &mut hash)?;
        let net = Network::read(file).with_context(|| format!("reading {}", path.display()))?;
        let id = &net.network_id;
        ensure!(ids.insert(id.clone()), "duplicate network_id: {id}");
        sources.push(json!({"path":path,"network_id":id,"sha256":format!("{:x}",hash.finalize())}));
        for g in net.graphs() {
            let t = g.period;
            let n = g.nodes.len();
            if !g.eligible_for_cl1() {
                periods.push(json!({"network_id":id,"t":t,"n":n,"excluded":"fewer_than_10_active","executed":0}));
                continue;
            }
            let now = Instant::now();
            let analysis = null::analyze(&g, s).with_context(|| format!("{id}, period {t}"))?;
            periods.push(json!({"network_id":id,"t":t,"n":n,"executed":analysis.executed,"seconds":now.elapsed().as_secs_f64()}));
            for (name, r) in null::NAMES.iter().zip(analysis.rows) {
                csv.serialize((
                    id,
                    "cl1",
                    t,
                    name,
                    format!("{:.5}", r.obs),
                    format!("{:.5}", r.mean),
                    format!("{:.5}", r.sd),
                    format!("{:.5}", r.p),
                    "sign_permutation_pcd",
                    r.reps,
                    n,
                ))?;
            }
            sides.write(&RecordBatch::try_new(
                schema.clone(),
                vec![
                    Arc::new(StringArray::from_iter_values(std::iter::repeat_n(id, n))),
                    Arc::new(Int64Array::from(vec![t; n])),
                    Arc::new(Int64Array::from(g.nodes)),
                    Arc::new(Int8Array::from(analysis.side)),
                ],
            )?)?;
        }
    }
    csv.flush()?;
    drop(csv);
    sides.finish()?;
    drop(sides);
    let manifest = json!({"contract":1,"engine":"rust","version":env!("CARGO_PKG_VERSION"),
        "commit":env!("BUILD_COMMIT"),"compiler":env!("COMPILER"),"os":env::consts::OS,"arch":env::consts::ARCH,
        "threads":rayon::current_num_threads(),"reps":s.reps,"seq_h":s.h,"batch":(null::BATCH),
        "null_seed":s.null_seed,"pcd_seed":s.pcd_seed,"rng":"Xoshiro256PlusPlus",
        "inputs":sources,"periods":periods,"seconds":start.elapsed().as_secs_f64(),"peak_rss_kib":peak_kib()});
    fs::write(
        tmp.path().join("run.json"),
        serde_json::to_vec_pretty(&manifest)?,
    )?;
    // Make the contents durable before the rename publishes them, and the rename after.
    for entry in fs::read_dir(tmp.path())? {
        File::open(entry?.path())?.sync_all()?;
    }
    sync_dir(tmp.path())?;
    publish(tmp.path(), out)?;
    sync_dir(parent)?;
    Ok(())
}

/// Rename the finished directory into place without replacing an existing one.
#[cfg(target_os = "linux")]
fn publish(tmp: &Path, out: &Path) -> io::Result<()> {
    use rustix::fs::{CWD, RenameFlags, renameat_with};
    use rustix::io::Errno;
    match renameat_with(CWD, tmp, CWD, out, RenameFlags::NOREPLACE) {
        // Some filesystems lack the flag. A plain rename after a check is the fallback.
        Err(Errno::INVAL | Errno::NOSYS | Errno::OPNOTSUPP) if !out.try_exists()? => {
            fs::rename(tmp, out)
        }
        result => Ok(result?),
    }
}

#[cfg(not(target_os = "linux"))]
fn publish(tmp: &Path, out: &Path) -> io::Result<()> {
    fs::rename(tmp, out)
}

/// Flush a directory entry list to disk. Directories cannot be opened this way on Windows.
fn sync_dir(dir: &Path) -> io::Result<()> {
    #[cfg(unix)]
    File::open(dir)?.sync_all()?;
    #[cfg(not(unix))]
    let _ = dir;
    Ok(())
}

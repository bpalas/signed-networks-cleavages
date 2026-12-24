"""Explicit Rust DF4 entry point for Python and experiment YAMLs."""

import argparse
import os
import subprocess
from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from signed_roles.paths import ROOT


def run_df4(
    networks: Sequence[Path],
    output: Path,
    *,
    reps: int = 1000,
    perm_reps: int = 1000,
    seq_h: int = 0,
    min_group: int = 5,
    threads: int = 1,
    pcd_seed: int = 42,
    null_seed: int = 11,
    binary: Path | None = None,
) -> pd.DataFrame:
    """Run all available clauses. The engine publishes a fresh output directory."""
    if (
        not networks
        or min(reps, perm_reps, min_group, threads) < 1
        or min(seq_h, pcd_seed, null_seed) < 0
    ):
        raise ValueError("invalid DF4 inputs or parameters")
    exe = binary or ROOT / "rust/target/release/signed-cleavages"
    if not exe.is_file():
        raise FileNotFoundError(
            f"{exe} missing. Run cargo build --release --locked --manifest-path rust/Cargo.toml"
        )
    cmd = [str(exe.resolve()), "df4"]
    for path in networks:
        cmd.extend(["--input", str(path.resolve())])
    for flag, value in [
        ("out-dir", output.resolve()),
        ("reps", reps),
        ("perm-reps", perm_reps),
        ("seq-h", seq_h),
        ("min-group", min_group),
        ("threads", threads),
        ("pcd-seed", pcd_seed),
        ("null-seed", null_seed),
    ]:
        cmd.extend([f"--{flag}", str(value)])
    subprocess.run(cmd, check=True)
    rows = pd.read_csv(output / "df4.csv", dtype={"network_id": str, "unit": str})
    if rows.duplicated(["network_id", "clause", "unit", "statistic"]).any():
        raise ValueError("duplicate DF4 result")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("networks", nargs="+", type=Path)
    args = parser.parse_args()
    folder = args.csv.with_suffix(".rust")
    run_df4(
        args.networks,
        folder,
        reps=int(os.environ.get("DF4_REPS_PCD", "1000")),
        perm_reps=int(os.environ.get("DF4_REPS_PERM", "1000")),
        seq_h=int(os.environ.get("DF4_SEQ_H", "0")),
        min_group=int(os.environ.get("DF4_MIN_GROUP", "5")),
        threads=int(os.environ.get("DF4_THREADS", "1")),
    )
    # Keep the path expected by the existing Python correction and reporting step.
    with TemporaryDirectory(dir=args.csv.parent) as tmp:
        staging = Path(tmp) / "df4.csv"
        staging.write_bytes((folder / "df4.csv").read_bytes())
        staging.replace(args.csv)


if __name__ == "__main__":
    main()

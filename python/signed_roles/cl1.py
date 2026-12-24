"""Explicit opt-in subprocess interface for the experimental Rust Cl1 engine."""

import subprocess
from collections.abc import Sequence
from pathlib import Path

from signed_roles.paths import ROOT


def run_cl1(
    networks: Sequence[Path],
    output: Path,
    *,
    reps: int = 1000,
    seq_h: int = 0,
    threads: int = 1,
    null_seed: int = 11,
    pcd_seed: int = 42,
    binary: Path | None = None,
) -> Path:
    """Publish a fresh result directory and return its path. Never replace an existing run."""
    if not networks or reps < 1 or threads < 1 or min(seq_h, null_seed, pcd_seed) < 0:
        raise ValueError("invalid Cl1 inputs or settings")
    exe = binary or ROOT / "rust/target/release/signed-cleavages"
    cmd = [str(exe.resolve()), "cl1"]
    for network in networks:
        cmd.extend(["--input", str(network.resolve())])
    for flag, value in [
        ("out-dir", output.resolve()),
        ("reps", reps),
        ("seq-h", seq_h),
        ("threads", threads),
        ("null-seed", null_seed),
        ("pcd-seed", pcd_seed),
    ]:
        cmd.extend([f"--{flag}", str(value)])
    subprocess.run(cmd, check=True)
    return output

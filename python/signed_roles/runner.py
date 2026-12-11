from __future__ import annotations

import shutil
import subprocess

import pandas as pd
import pyarrow.ipc as ipc
import pyarrow as pa

from signed_roles.manifest import Batch
from signed_roles.paths import JULIA_ENTRY, JULIA_PROJECT, ROOT


def julia_executable() -> str:
    exe = shutil.which("julia")
    if exe is None:
        raise RuntimeError("julia not found on PATH")
    return exe


def run_batch(batch: Batch, threads: str = "auto") -> pd.DataFrame:
    manifest = batch.write()
    cmd = [
        julia_executable(),
        f"--project={JULIA_PROJECT}",
        f"--threads={threads}",
        str(JULIA_ENTRY),
        str(manifest),
    ]
    subprocess.run(cmd, cwd=ROOT, check=True)
    with pa.memory_map(str(batch.output), "r") as source:
        return ipc.open_file(source).read_all().to_pandas()

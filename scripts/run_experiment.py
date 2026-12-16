"""Run an experiment declared in configs/experiments/<name>.yaml and record how
its results were produced (commit, config, commands, timings) in run.json.

A step is either {julia: script, out: file, inputs: [globs]} or
{python: script, args: [...]}; "{output}" in arguments expands to the
experiment's output directory. A {parallel: [steps]} entry runs its steps at
the same time."""

from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
JULIA = ["julia", "--project=julia/SignedRoles"]


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def expand(patterns: list[str]) -> list[str]:
    paths = []
    for pattern in patterns:
        matches = sorted(glob.glob(pattern, root_dir=ROOT))
        if not matches:
            raise SystemExit(f"no file matches {pattern}")
        paths.extend(matches)
    return paths


def command(step: dict, output: Path) -> tuple[str, list[str]]:
    if "julia" in step:
        cmd = [*JULIA, step["julia"], str(output / step["out"]), *expand(step["inputs"])]
        return step.get("name", Path(step["out"]).stem), cmd
    if "python" in step:
        args = [str(a).replace("{output}", str(output)) for a in step.get("args", [])]
        return step.get("name", Path(step["python"]).stem), [sys.executable, step["python"], *args]
    raise SystemExit(f"step needs 'julia' or 'python': {step}")


def launch(step: dict, output: Path, env: dict, dry_run: bool) -> tuple[dict, subprocess.Popen | None]:
    name, cmd = command(step, output)
    record = {"name": name, "command": cmd}
    if dry_run:
        print(" ".join(cmd))
        return record, None
    print(f"[{name}] start", flush=True)
    record["started"] = time.time()
    with open(output / f"{name}.log", "w") as log:
        process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    return record, process


def finish(record: dict, process: subprocess.Popen | None) -> dict:
    if process is None:
        return record
    record["returncode"] = process.wait()
    record["seconds"] = round(time.time() - record.pop("started"), 1)
    print(f"[{record['name']}] exit {record['returncode']} in {record['seconds']} s", flush=True)
    if record["returncode"] != 0:
        raise SystemExit(f"step {record['name']} failed")
    return record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    output = ROOT / spec["output"]
    output.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, **{k: str(v) for k, v in spec.get("env", {}).items()}}
    run = {
        "experiment": spec["name"],
        "config": str(args.config),
        "spec": spec,
        "commit": git("rev-parse", "HEAD"),
        "dirty": bool(git("status", "--porcelain", "--untracked-files=no")),
        "started": datetime.now(UTC).isoformat(timespec="seconds"),
        "host": platform.platform(),
        "python": platform.python_version(),
        "steps": [],
    }
    for step in spec["steps"]:
        group = step.get("parallel", [step])
        launched = [launch(s, output, env, args.dry_run) for s in group]
        run["steps"].extend(finish(record, process) for record, process in launched)
    if args.dry_run:
        return
    run["finished"] = datetime.now(UTC).isoformat(timespec="seconds")
    (output / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
    print(f"wrote {output / 'run.json'}")


if __name__ == "__main__":
    main()

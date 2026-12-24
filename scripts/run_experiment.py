"""Run an experiment declared in configs/experiments/<name>.yaml and record how
its results were produced (commit, config, commands, timings) in run.json.

A step is either {julia: script, out: file, inputs: [globs]} or
{python: script, args: [...]}; "{output}" in arguments expands to the
experiment's output directory. A {parallel: [steps]} entry runs its steps at
the same time. DF4 steps support --df4-backend rust or julia."""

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


def command(step: dict, output: Path, dry_run: bool = False) -> tuple[str, list[str]]:
    if "df4_backend" in step or "julia" in step:
        patterns = [p.replace("{output}", str(output)) for p in step["inputs"]]
        inputs = patterns if dry_run and "df4_backend" in step else expand(patterns)
        if step.get("df4_backend") == "rust":
            engine = [sys.executable, "-m", "signed_roles.rust_df4"]
        else:
            engine = [*JULIA, step.get("julia", "julia/df4.jl")]
        cmd = [*engine, str(output / step["out"]), *inputs]
        return step.get("name", Path(step["out"]).stem), cmd
    if "python" in step:
        args = [str(a).replace("{output}", str(output)) for a in step.get("args", [])]
        return step.get("name", Path(step["python"]).stem), [sys.executable, step["python"], *args]
    raise SystemExit(f"step needs 'julia' or 'python': {step}")


def threads_env(env: dict, group: list[dict]) -> dict:
    julia_steps = sum("julia" in s or "df4_backend" in s for s in group) or 1
    threads = env.get("JULIA_NUM_THREADS") or str(max(1, (os.cpu_count() or 1) // julia_steps))
    return {**env, "JULIA_NUM_THREADS": threads, "OPENBLAS_NUM_THREADS": env.get("OPENBLAS_NUM_THREADS", "1")}


def launch(step: dict, output: Path, env: dict, dry_run: bool) -> tuple[dict, subprocess.Popen | None]:
    name, cmd = command(step, output, dry_run)
    record = {"name": name, "command": cmd}
    if "df4_backend" in step:
        record["backend"] = step["df4_backend"]
        env = {**env, "DF4_THREADS": env["JULIA_NUM_THREADS"]}
    if "julia" in step or "df4_backend" in step:
        record["threads"] = int(env["JULIA_NUM_THREADS"])
    if dry_run:
        print(" ".join(cmd))
        return record, None
    print(f"[{name}] start", flush=True)
    record["started"] = time.time()
    with open(output / f"{name}.log", "w") as log:
        process = subprocess.Popen(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    return record, process


def finish(launched: list[tuple[dict, subprocess.Popen | None]]) -> list[dict]:
    """Wait for every step, timing each one when it exits rather than when the
    ones before it in the group do."""
    pending = [(r, p) for r, p in launched if p is not None]
    while pending:
        for record, process in list(pending):
            if process.poll() is None:
                continue
            pending.remove((record, process))
            record["returncode"] = process.returncode
            record["seconds"] = round(time.time() - record.pop("started"), 1)
            print(f"[{record['name']}] exit {record['returncode']} in {record['seconds']} s", flush=True)
        time.sleep(0.5)
    failed = [r["name"] for r, _ in launched if r.get("returncode", 0) != 0]
    if failed:
        raise SystemExit(f"steps failed: {', '.join(failed)}")
    return [r for r, _ in launched]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--df4-backend", choices=["rust", "julia"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    spec = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    backend = args.df4_backend or spec.get("df4_backend", "julia")
    if backend not in ("rust", "julia"):
        parser.error("unknown df4_backend")
    steps = [s for step in spec["steps"] for s in step.get("parallel", [step])]
    for entry in steps:
        if "df4" in entry and ("python" in entry or "julia" in entry or entry["df4"] is not True):
            parser.error("expected a standalone df4: true step")
        if "df4_backend" in entry:
            parser.error("set df4_backend at the experiment level")
    df4_steps = [s for s in steps if s.get("df4") or s.get("julia") == "julia/df4.jl"]
    if (args.df4_backend or "df4_backend" in spec) and not df4_steps:
        parser.error("no DF4 step in this experiment")
    for step in df4_steps:
        step["df4_backend"] = backend
    output = ROOT / (args.output or spec["output"])
    protect = df4_steps and (backend == "rust" or args.df4_backend or "df4_backend" in spec)
    if protect and output.exists() and any(output.iterdir()) and not args.dry_run:
        parser.error("choose a fresh --output directory for DF4")
    spec["output"] = str(output)
    if df4_steps:
        spec["df4_backend"] = backend
    if not args.dry_run:
        output.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, **{k: str(v) for k, v in spec.get("env", {}).items()}}
    budget = int(env["DF4_THREADS"]) if df4_steps and "DF4_THREADS" in env else None
    if budget is not None and budget < 1:
        parser.error("DF4_THREADS must be positive")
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
        group_env = threads_env(env, group)
        if budget and any("df4_backend" in s for s in group):
            workers = sum("julia" in s or "df4_backend" in s for s in group)
            group_env["JULIA_NUM_THREADS"] = str(max(1, budget // workers))
        width = budget if budget and any("df4_backend" in s for s in group) else max(1, len(group))
        for start in range(0, len(group), width):
            chunk = group[start:start + width]
            run["steps"].extend(finish([launch(s, output, group_env, args.dry_run) for s in chunk]))
    if args.dry_run:
        return
    run["finished"] = datetime.now(UTC).isoformat(timespec="seconds")
    (output / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
    print(f"wrote {output / 'run.json'}")


if __name__ == "__main__":
    main()

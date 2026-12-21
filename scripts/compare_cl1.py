"""Paired Cl1 calibration on the four static parity fixtures."""

import argparse
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
from signed_roles.cl1 import run_cl1
from signed_roles.paths import ROOT

NETWORKS = [
    ROOT / "tests/parity/graphs" / f"{name}.edges.arrow"
    for name in ("planted-100", "planted-200", "planted-300", "random-150")
]


def run_rust(out: Path, threads: int, reps: int, seeds: int):
    runs = []
    for h in (0, 10):
        for i in range(seeds):
            folder = out / f"h{h}-s{i}"
            start = time.perf_counter()
            run_cl1(
                NETWORKS,
                folder,
                threads=threads,
                reps=reps,
                seq_h=h,
                pcd_seed=42 + i,
                null_seed=11 + i,
            )
            elapsed = time.perf_counter() - start
            runs.append(
                {
                    "folder": str(folder.resolve()),
                    "h": h,
                    "pcd_seed": 42 + i,
                    "null_seed": 11 + i,
                    "wall_seconds": elapsed,
                }
            )
    (out / "runs.json").write_text(json.dumps(runs, indent=2))
    return runs


KEY = ["network_id", "unit", "clause", "statistic"]


def compare(reference, hybrid, panels):
    """Require full key coverage before comparing either engine."""
    from signed_roles.df4 import STATISTICS, tested_units

    expected = {
        (*key, clause, stat)
        for key in panels[KEY[:2]].itertuples(index=False, name=None)
        for clause, stats in [
            ("cl1", ("pol_e", "cc_pos", "cc_neg", "assigned_share")),
            ("cl4", ("concordance",)),
        ]
        for stat in stats
    }
    tables = []
    for rows in (reference, hybrid):
        rows = rows.copy().reset_index(drop=True)
        if (
            rows.duplicated(KEY).any()
            or set(rows[KEY].itertuples(index=False, name=None)) != expected
        ):
            raise ValueError("missing, duplicate or unexpected metric")
        units = tested_units(rows)
        rows["q"] = units["q"]
        if rows.loc[rows.statistic.isin(STATISTICS["cl1"] + STATISTICS["cl4"]), "q"].isna().any():
            raise ValueError("undefined primary decision")
        tables.append(rows)
    pairs = tables[0].merge(tables[1], on=KEY, suffixes=("_julia", "_rust"), validate="1:1")
    pairs = pairs.merge(panels, on=KEY[:2], validate="m:1")
    cl1 = pairs.clause == "cl1"
    if any(
        (pairs.loc[cl1, f"n_{engine}"] != pairs.loc[cl1, "n"]).any() for engine in ("rust", "julia")
    ):
        raise ValueError("active panel mismatch")
    for field in ("obs", "null_mean", "p", "reps"):
        pairs[f"delta_{field}"] = pairs[f"{field}_rust"] - pairs[f"{field}_julia"]
    pairs["decision_change"] = ((pairs.q_julia < 0.05) != (pairs.q_rust < 0.05)).where(
        pairs.q_julia.notna()
    )
    return pairs


def collect(runs):
    tables = []
    for run in runs:
        folder = Path(run["folder"])
        julia = pd.read_csv(folder / "julia.csv")
        rust = pd.concat([pd.read_csv(folder / f) for f in ("cl1.csv", "rust_cl4.csv")])
        panels = pd.read_csv(folder / "paired.csv")
        if set(panels.network_id) != {p.name.removesuffix(".edges.arrow") for p in NETWORKS}:
            raise ValueError("missing fixture")
        pairs = compare(julia, rust, panels)
        tables.append(
            pairs.assign(h=run["h"], pcd_seed=run["pcd_seed"], null_seed=run["null_seed"])
        )
    result = pd.concat(tables, ignore_index=True)
    index = ["pcd_seed", "null_seed", *KEY]
    fields = ["obs_julia", "obs_rust", "agreement", "neutral_disagreement"]
    baseline, stopped = [
        result[result.h == h].set_index(index)[fields].sort_index() for h in (0, 10)
    ]
    pd.testing.assert_frame_equal(baseline, stopped, check_exact=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--reps", type=int, default=199)
    parser.add_argument("--cl4-reps", type=int)
    parser.add_argument("--seeds", type=int, default=5)
    args = parser.parse_args()
    if args.seeds < 1 or (args.cl4_reps is not None and args.cl4_reps < 1):
        parser.error("--seeds and --cl4-reps must be positive")
    args.out.mkdir(exist_ok=True, parents=True)
    runs = run_rust(args.out, args.threads, args.reps, args.seeds)
    start = time.perf_counter()
    subprocess.run(
        [
            "julia",
            "--project=julia/SignedRoles",
            "-t",
            str(args.threads),
            "julia/compare_cl1.jl",
            str(args.out.resolve() / "runs.json"),
            str(args.reps),
            str(args.cl4_reps if args.cl4_reps is not None else args.reps),
            *NETWORKS,
        ],
        cwd=ROOT,
        check=True,
    )
    times = {
        "julia_validation_process_seconds": time.perf_counter() - start,
        "rust_process_seconds": [r["wall_seconds"] for r in runs],
    }
    (args.out / "times.json").write_text(json.dumps(times, indent=2))
    collect(runs).to_csv(args.out / "comparison.csv", index=False)


if __name__ == "__main__":
    main()

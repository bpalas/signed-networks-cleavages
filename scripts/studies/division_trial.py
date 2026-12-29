"""Study 14. Does the similarity of two layers tell a shared division? Known answers first.

python scripts/studies/division_trial.py results/division --system scotus --origins 0,1
"""

import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.division import block, compare, layer
from signed_roles.plant import plant

from scripts.studies import identification as study

SEED = 20261229
CASES = {
    "tendencies": 0.0,
    "stable": 4.0,
    "stable-2": 2.0,
    "mixed": 4.0,
    "fragmented": 4.0,
    "turn": 4.0,
    "weights": 4.0,
}
PAST = ("prior", "origin")


def divisions(camps, size, rng):
    """The real division and others with the people shuffled, all with little overlap."""
    found = [camps]
    while len(found) < size:
        w = study.unrelated(camps, rng, 0.08)
        if all(np.corrcoef(w, u)[0, 1] ** 2 <= 0.2 for u in found):
            found.append(w)
    return found


def simulate(case, topics, source, rng):
    """Tables with a known division and the group of each topic."""
    order = {t: k for k, t in enumerate(rng.permutation(topics))}
    group = {t: {"mixed": order[t] // 3, "fragmented": order[t]}.get(case, 0) for t in topics}
    camps = divisions(source.camps, max(2, 1 + max(group.values())), rng)
    tables = {}
    for (p, t), x in source.tables.items():
        rows = np.tile(camps[group[t]], (x.shape[1], 1))
        if p == "test" and case == "turn":
            rows = np.tile(camps[1], (x.shape[1], 1))
        if case == "weights":
            leading = rng.random(x.shape[1]) < (1 - study.MAJOR if p == "test" else study.MAJOR)
            rows = np.where(leading[:, None], camps[0], camps[1])
        tables[p, t] = plant(x, rows, CASES[case], rng)
    return tables, group


def rows(topics, tables, rng, *, legacy=False):
    parts = {key: block(x, rng, legacy=legacy) for key, x in tables.items()}
    past = {t: [b for p in PAST for b in parts[p, t]] for t in topics}
    for a, b in combinations(topics, 2):
        yield "topics", a, b, compare(layer(past[a]), layer(past[b]))
    for t in topics:
        rest = [b for other in topics if other != t for b in past[other]]
        yield "rest", t, "", compare(layer(past[t]), layer(rest))
    whole = {p: layer([b for t in topics for b in parts[p, t]]) for p in (*PAST, "test")}
    for a, b in (("prior", "origin"), ("origin", "test")):
        yield "time", a, b, compare(whole[a], whole[b])


def truth(case, kind, a, b, group):
    """Same division or not, only where the simulation settles it."""
    if case in ("real", "tendencies"):
        return None
    if kind == "topics":
        return None if case in ("turn", "weights") else group[a] == group[b]
    if kind == "rest":
        return {"stable": True, "stable-2": True, "fragmented": False}.get(case)
    return b != "test" if case in ("turn", "weights") else True


def replicate(job):
    k, case, rep, legacy = job
    topics, origins = study.STATE
    source, group = origins[k], {}
    rng = np.random.default_rng([SEED, k, ["real", *CASES].index(case), rep])
    tables = source.tables
    if case != "real":
        tables, group = simulate(case, topics, source, rng)
    return [
        {
            "origin": source.year,
            "case": case,
            "rep": rep,
            "kind": kind,
            "a": a,
            "b": b,
            "p_a": c.p_first,
            "p_b": c.p_second,
            "similarity": c.similarity,
            "verdict": c.verdict,
            "truth": {True: "same", False: "different"}.get(truth(case, kind, a, b, group), ""),
        }
        for kind, a, b, c in rows(topics, tables, rng, legacy=legacy)
    ]


def summarize(frame):
    for keys, g in frame.groupby(["kind", "origin", "case", "truth"], sort=False):
        known = g[g.verdict != "undetermined"]
        yield dict(zip(("kind", "origin", "case", "truth"), keys, strict=True)) | {
            "reps": g.rep.nunique(),
            "strength_found": ((g.p_a <= 0.05).mean() + (g.p_b <= 0.05).mean()) / 2,
            "decided": len(known) / len(g),
            "called_same": (known.verdict == "same").mean() if len(known) else np.nan,
            "low": known.similarity.quantile(0.1),
            "median": known.similarity.median(),
            "high": known.similarity.quantile(0.9),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--system", choices=["scotus", "un"], required=True)
    parser.add_argument("--origins", default="0,1")
    parser.add_argument("--cases", default=",".join(CASES))
    parser.add_argument("--reps", type=int, default=16)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument(
        "--legacy", action="store_true", help="Reproduce the original serial paths of study 14"
    )
    args = parser.parse_args()
    began, state = time.time(), study.load(args.system)
    chosen = [int(k) for k in args.origins.split(",")]
    jobs = [(k, "real", r, args.legacy) for k in chosen for r in range(3)]
    jobs += [
        (k, c, r, args.legacy)
        for r in range(args.reps)
        for k in chosen
        for c in args.cases.split(",")
    ]
    with ProcessPoolExecutor(args.workers, initializer=study.share, initargs=(state,)) as pool:
        frame = pd.DataFrame([row for found in pool.map(replicate, jobs) for row in found])
    args.output.mkdir(parents=True, exist_ok=True)
    table = pd.DataFrame(summarize(frame)).sort_values(["kind", "origin"], kind="stable")
    table.to_csv(args.output / f"summary-{args.system}.csv", index=False, float_format="%.4f")
    real = frame[frame.case == "real"].drop(columns=["case", "truth"])
    real.to_csv(args.output / f"real-{args.system}.csv", index=False, float_format="%.4f")
    print(table.round(2).to_string(index=False))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()

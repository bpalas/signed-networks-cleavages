"""Trial of a noise-corrected definition of a division, on planted votes with real margins.

python scripts/studies/division_trial.py docs/studies/definition --system scotus --origins 0,1
"""

import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from signed_roles.geometry import Unidentified, geometry, overlap
from signed_roles.plant import plant

from scripts.studies import identification as study

CASES = (
    ("tendencies", 0.0),
    ("stable", 2.0),
    ("stable", 4.0),
    ("turn", 2.0),
    ("turn", 4.0),
    ("weights", 4.0),
    ("fragmented", 4.0),
)


def rasch(x, steps=60):
    """Residual and variance of each vote given one effect per person and one per decision."""
    seen = np.isfinite(x)
    y = np.nan_to_num((x + 1) / 2) * seen
    a, b = np.zeros(x.shape[0]), np.zeros(x.shape[1])
    for _ in range(steps):
        for people in (True, False):
            p = expit(a[:, None] + b) * seen
            over = 1 if people else 0
            var = (p * (1 - p)).sum(axis=over)
            step = np.clip((y - p).sum(axis=over) / np.maximum(var, 1e-3), -1, 1)
            if people:
                a = np.clip(a + step, -9, 9)
            else:
                b = np.clip(b + step, -9, 9)
    p = expit(a[:, None] + b) * seen
    return y - p, p * (1 - p), seen, p


def layer(x, rng, draws=16):
    """Products of pairs minus their mean over tables with the same margins, and information."""
    n = len(x)
    x = x[:, (x == 1).any(axis=0) & (x == -1).any(axis=0)]
    if x.shape[1] < 2:
        return np.zeros((n, n)), np.zeros((n, n))
    residual, var, seen, p = rasch(x)
    flat = np.ones(x.shape[::-1])
    mean, y = 0, plant(x, flat, 0.0, rng, 30)
    for _ in range(draws):
        y = plant(y, flat, 0.0, rng, 3)
        r = np.where(seen, (np.nan_to_num(y) + 1) / 2 - p, 0)
        mean = mean + r @ r.T / draws
    root = np.sqrt(var)
    return residual @ residual.T - mean, root @ root.T


def halves(x, rng):
    order = rng.permutation(x.shape[1])
    return [layer(x[:, order[i::2]], rng) for i in (0, 1)]


def inner(a, b):
    """Products ab, aa and bb under one common weight per pair. No half meets itself."""
    upper = np.triu_indices(len(a[0][0]), 1)
    info = np.array([h[1][upper] for h in (*a, *b)])
    ok = info.min(axis=0) > 0.02
    if ok.sum() < 3:
        return np.zeros(3)
    w = 1 / (1 / info[:, ok]).sum(axis=0)
    a1, a2, b1, b2 = (h[0][upper][ok] / h[1][upper][ok] for h in (*a, *b))
    parts = (a1 + a2) * (b1 + b2) / 4, a1 * a2, b1 * b2
    return np.array([(w * part).sum() / w.sum() for part in parts])


def measure(topics, tables, rng):
    pooled = {
        p: halves(np.hstack([tables[p, t] for t in topics]), rng)
        for p in ("prior", "origin", "test")
    }
    row = dict(zip(("ab", "aa", "bb"), inner(pooled["origin"], pooled["test"]), strict=True))
    by_topic = [halves(tables["origin", t], rng) for t in topics]
    pairs = np.array([inner(a, b) for a, b in combinations(by_topic, 2)]).sum(axis=0)
    row |= {"topics_ab": pairs[0], "topics_norm": pairs[1:].mean()}
    try:
        old = {
            p: geometry(study.scores([tables[p, t] for t in topics if tables[p, t].shape[1]]))
            for p in ("origin", "test")
        }
        row["old_memory"] = overlap(old["origin"], old["test"])
        row["old_concentration"] = old["origin"].concentration
    except Unidentified:
        pass
    return row


def replicate(job):
    k, case, rep = job
    topics, origins = study.STATE
    (name, theta), source = CASES[case], origins[k]
    rng = np.random.default_rng([33, k, case, rep])
    if name == "fragmented":
        own = {t: study.unrelated(source.camps, rng) for t in topics}
        tables = {
            (p, t): plant(x, np.tile(own[t], (x.shape[1], 1)), theta, rng)
            for (p, t), x in source.tables.items()
        }
    else:
        tables, _ = study.scenario(name, theta, topics, source, rng)
    found = measure(topics, tables, rng)
    return {"origin": source.year, "scenario": name, "theta": theta, "rep": rep} | found


def judge(frame):
    """Similarity only where both strengths exceed every value seen without a division."""
    null = frame[frame.scenario == "tendencies"].groupby("origin")[["aa", "bb"]].max()
    floor = null.reindex(frame.origin).to_numpy()
    clear = (frame[["aa", "bb"]].to_numpy() > np.maximum(floor, 0)).all(axis=1)
    value = frame.ab / np.sqrt((frame.aa * frame.bb).where(clear))
    return frame.assign(similarity=value, decided=clear)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output", type=Path)
    parser.add_argument("--system", choices=["scotus", "un"], required=True)
    parser.add_argument("--origins", default="0,1")
    parser.add_argument("--reps", type=int, default=20)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    began, state = time.time(), study.load(args.system)
    chosen = [int(k) for k in args.origins.split(",")]
    jobs = [(k, c, r) for r in range(args.reps) for k in chosen for c in range(len(CASES))]
    with ProcessPoolExecutor(args.workers, initializer=study.share, initargs=(state,)) as pool:
        rows = list(pool.map(replicate, jobs))
    for k in chosen:
        source = state[1][k]
        for rep in range(5):
            found = measure(state[0], source.tables, np.random.default_rng([34, k, rep]))
            rows.append({"origin": source.year, "scenario": "real", "theta": np.nan} | found)
    frame = judge(pd.DataFrame(rows))
    args.output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.output / f"trial-{args.system}.csv", index=False, float_format="%.5f")
    keys = ["origin", "scenario", "theta"]
    g = frame.groupby(keys, sort=False, dropna=False)
    table = g.agg(
        reps=("ab", "size"),
        decided=("decided", "mean"),
        similarity=("similarity", "median"),
        low=("similarity", lambda v: v.quantile(0.1)),
        high=("similarity", lambda v: v.quantile(0.9)),
        old_memory=("old_memory", "median"),
        old_concentration=("old_concentration", "median"),
    )
    table["topics"] = g.topics_ab.sum() / g.topics_norm.sum()
    print(table.round(2).reset_index().to_string(index=False))
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()

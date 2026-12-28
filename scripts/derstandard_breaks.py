"""Gradual drift or break in DerStandard camps, 2019 to early 2022. Protocol in
docs/research/derstandard-persistence.md. Only aggregates go to stdout."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations, repeat

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import (
    EXTRA,
    LATER,
    ORIGIN,
    OUT,
    RESERVED,
    halves,
    load,
    prepare,
)
from scripts.derstandard_transfer import PAIRS
from scripts.fetch_derstandard import table

QUARTERS = sorted([ORIGIN, *LATER, *EXTRA])


def pandemic_articles():
    """Articles with a coronavirus tag at any level."""
    fields = ["Article_Id", "Topic_Labels"]
    data = pd.concat(
        table(f"articles_files/articles_file_{y}.tsv", usecols=fields, dtype=str)
        for y in range(20, 23)
    )
    return set(
        data[data.Topic_Labels.str.contains("corona|covid", case=False, na=False)].Article_Id
    )


def split_camps(quarter, drop=frozenset(), suffix=""):
    path = OUT / f"halves-{quarter}{suffix}.parquet"
    if not path.exists():
        votes, out = load(quarter), {}
        votes = votes[~votes.article.isin(drop)]
        for p, pair in enumerate(PAIRS):
            seed = [45, sorted([*QUARTERS, *RESERVED]).index(quarter), p]
            for h, z in enumerate(halves(votes[~votes.topic.isin(pair)], seed)):
                out[f"{p}{h}"] = z
        pd.DataFrame(out).fillna(0).to_parquet(path)
    return pd.read_parquet(path)


def changes(camps, weights):
    """Excess camp change for each quarter pair. camps is voters by quarters by halves,
    zero when unknown. weights has one row per resample. Returns resamples by pairs."""
    known = (camps != 0).all(axis=2)
    out = []
    for a, b in combinations(range(camps.shape[1]), 2):
        common = known[:, a] & known[:, b]
        x, y, w = camps[common, a], camps[common, b], weights[:, common]
        sides = [(x[:, 0], x[:, 1]), (y[:, 0], y[:, 1])]
        sides += [(x[:, i], y[:, j]) for i in (0, 1) for j in (0, 1)]
        same = w @ np.stack([u == v for u, v in sides], axis=1) / w.sum(axis=1, keepdims=True)
        same = np.maximum(same, 1 - same)
        out.append(same[:, :2].mean(axis=1) - same[:, 2:].mean(axis=1))
    return np.stack(out, axis=1)


def crossing(change, quarters):
    """Extra change when a pair crosses each date, with a free effect for every lag."""
    a, b = np.array(list(combinations(range(quarters), 2))).T
    lags = (b - a)[:, None] == np.arange(1, quarters)
    out = []
    for tau in range(2, quarters - 1):
        design = np.column_stack([lags, (a < tau) & (b >= tau)]).astype(float)
        out.append(np.linalg.pinv(design)[-1] @ change.T)
    return np.stack(out, axis=1)


def analyse(camps, rng, reps=1000):
    n, quarters = camps.shape[:2]
    weights = np.vstack([np.ones(n), rng.multinomial(n, np.full(n, 1 / n), reps)])
    change = changes(camps, weights)
    effect = crossing(change, quarters)
    value, draws = effect[0], effect[1:]
    sd = draws.std(axis=0)
    width = np.quantile((abs(draws - value) / sd).max(axis=1), 0.95) * sd
    dates = pd.DataFrame(
        {
            "tau": range(2, quarters - 1),
            "effect": value,
            "low": value - width,
            "high": value + width,
        }
    )
    dates["break"] = (dates.effect >= 0.02) & (dates.low > 0)
    a, b = np.array(list(combinations(range(quarters), 2))).T
    low, high = np.percentile(change[1:], [2.5, 97.5], axis=0)
    pairs = pd.DataFrame({"first": a, "second": b, "change": change[0], "low": low, "high": high})
    return dates, pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--without-pandemic", action="store_true", help="post hoc sensitivity")
    parser.add_argument("--reserved", action="store_true", help="add April-December 2022")
    args = parser.parse_args()
    suffix = "-without-pandemic" if args.without_pandemic else ""
    period = "-2022" if args.reserved else ""
    quarters = [*QUARTERS, *RESERVED] if args.reserved else QUARTERS
    drop = pandemic_articles() if suffix else frozenset()
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(prepare, quarters))
    with ProcessPoolExecutor(3) as pool:
        tables = list(pool.map(split_camps, quarters, repeat(drop), repeat(suffix)))
    voters = sorted(set().union(*(t.index for t in tables)))
    names = pd.Series(quarters)
    dates, pairs = [], []
    for p, pair in enumerate(PAIRS):
        x = [t[[f"{p}0", f"{p}1"]].reindex(voters, fill_value=0).to_numpy() for t in tables]
        d, c = analyse(np.stack(x, axis=1), np.random.default_rng([46, p]))
        d["tau"] = d.tau.map(names)
        c["first"], c["second"] = c["first"].map(names), c["second"].map(names)
        dates.append(d.assign(pair="+".join(pair)))
        pairs.append(c.assign(pair="+".join(pair)))
    docs = ROOT / "docs" / "research"
    for name, frames in (("breaks", dates), ("changes", pairs)):
        frame = pd.concat(frames, ignore_index=True)
        frame.to_csv(
            docs / f"derstandard-{name}{suffix}{period}.csv", index=False, float_format="%.6f"
        )
        print(frame.to_string())

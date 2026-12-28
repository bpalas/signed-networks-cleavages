"""What does the global division add to what is already known? Third part of experiment 09.

Logistic models of the pairs that `reach` and `reach_core` keep. Each one is compared with the same
model plus the axis. Weights come from earlier windows only. Four levels of knowledge:

- sum: the tendency of each actor, added.
- actor: also the distance between both tendencies and their product.
- known: also the affiliation of both, where there is one.
- local: the actor model with the paths of two and three steps.

Pairs without common neighbours are scaled and fitted on their own, and so is every other bin: next to
known pairs their scores are tiny, and a joint model barely moves with them. It is repeated with an
axis that is right about every stranger. A small gain means something only if that perfect axis would
have gained much more.

    python -m scripts.reach_origin un-core ep-core derstandard-core movielens-core ep chile
"""

import sys
import warnings

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_INTERIM
from sklearn.linear_model import LogisticRegression

from scripts import layer_bench as bench
from scripts import reach
from scripts.reach import BINS, balance, between_windows, pooled, resample, weights

ACTOR = ["tendency", "gap", "product"]
AFFILIATION = {"ep": ["same", "block"], "chile": ["same"]}
KEYS = ["window", "topic", "draw", "level"]
ROWS = 60_000


def models(affiliation):
    base = {"sum": ["tendency"], "actor": ACTOR, "local": [*ACTOR, "two", "three"]}
    if affiliation:
        base["known"] = ACTOR + affiliation
    return base | {f"{k} + axis": [*v, "axis"] for k, v in base.items()}


def cell_scaled(d, columns):
    """One scale per cell, since the size of a score depends on how much was observed."""
    spread = d.groupby(KEYS)[columns].transform("std").replace(0, 1)
    return d.assign(**{c: d[c] / spread[c] for c in columns}).fillna(dict.fromkeys(columns, 0))


def fit(train, columns, rng):
    if len(train) > ROWS:
        train = train.iloc[rng.choice(len(train), ROWS, replace=False)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = LogisticRegression(class_weight="balanced", max_iter=300)
        model.fit(train[columns], train.y > 0)
    return lambda d: model.decision_function(d[columns])


def forecast(d, affiliation):
    """Every model on every window, fitted on the earlier ones."""
    d = cell_scaled(d, [*ACTOR, "two", "three", "axis", *[c for c in affiliation if c != "same"]])
    rng, parts = np.random.default_rng(3), []
    for window in sorted(d.window.unique())[1:]:
        train, test = d[d.window < window], d[d.window == window].copy()
        if train.y.nunique() < 2:
            continue
        for model, columns in models(affiliation).items():
            test[model] = fit(train, columns, rng)(test)
        parts.append(test)
    return pd.concat(parts, ignore_index=True) if parts else d[:0]


def gains(d, affiliation=(), scopes=("every", *BINS)):
    """AUC of every model and what the axis adds to it, over all pairs and by common neighbours."""
    affiliation = list(affiliation)
    combined, out = models(affiliation), []
    names = ["axis", *affiliation, *combined]
    for scope in scopes:
        t = forecast(d if scope == "every" else d[d.bin == scope], affiliation)
        actors, codes = np.unique(t[["i", "j"]], return_inverse=True)
        codes, noise, y = codes.reshape(-1, 2), weights(actors) if len(t) else None, t.y.to_numpy()
        size, mean, draws, window = [], [], [], []
        for key, at in t.groupby(KEYS).indices.items():
            p, q = (y[at] > 0).sum(), (y[at] < 0).sum()
            if min(p, q) < 10:
                continue
            w = noise[:, codes[at, 0]] * noise[:, codes[at, 1]]
            values = [t[m].to_numpy(float)[at] for m in names]
            window.append(key[0])
            size.append(balance(p, q))
            mean.append([bench.auc(y[at], v) for v in values])
            draws.append([resample(y[at], v, w) for v in values])
        if not size:
            continue
        cells, window, size = pd.DataFrame(mean, columns=names), np.array(window), np.array(size)
        draws = {m: pooled([c[k] for c in draws]) for k, m in enumerate(names)}
        row = {"scope": scope, "pairs": len(t), "cells": len(size)}
        out += [row | {"what": m, "value": np.average(cells[m], weights=size)} for m in names]
        for b in [m for m in combined if "+" not in m]:
            gap = (cells[f"{b} + axis"] - cells[b]).to_numpy()
            low, high = np.quantile(draws[f"{b} + axis"] - draws[b], [0.025, 0.975])
            gain = {"what": f"axis over {b}", "value": np.average(gap, weights=size)}
            gain |= {"low": low, "high": high} | between_windows(gap, size, window)
            out.append(row | gain)
    return pd.DataFrame(out)


def perfect(d):
    """The same pairs with an axis that is right about every stranger, in its usual size."""
    far = d.bin == "0"
    return d.assign(axis=d.axis.where(~far, d.y * d.axis[far].abs().median()))


def main(file):
    affiliation = AFFILIATION.get(file.split("-")[0], [])
    d = pd.read_parquet(DATA_INTERIM / "reach" / f"{file}-pairs.parquet")
    if affiliation:
        d = d[d.same.notna()].reset_index(drop=True)
    best = gains(perfect(d), affiliation, ["0"])
    best = best[best.what.str.startswith("axis over")]
    best = best[["scope", "what", "value"]].assign(what="perfect " + best.what)
    table = pd.concat([gains(d, affiliation), best]).assign(dataset=file)
    table.to_csv(reach.OUT / f"{file}-origin.csv", index=False, float_format="%.4f")
    print(f"\n{file}")
    print(table[table.scope.isin(["every", "0"])].round(3).to_string(index=False), flush=True)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        main(f)

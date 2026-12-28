"""Would separate topics have been noticed in Chile, given how often a topic label is wrong?

    python -m scripts.chile_integration

Repeats the measure of experiment 06 (AUC with the real topics minus AUC with topics shuffled
among articles) on the observed signs and on signs simulated over the same network. In the
simulated worlds every person has a side. Topics share it, or each topic has its own.
"""

import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache

import numpy as np
import pandas as pd

from scripts import layer_bench as bench
from scripts import layer_models as models
from scripts.chile_validation import OUT, relations

FILE = bench.CACHE / "chile-edges.parquet"
CONFIG = models.FAMILIES["logistic"]["features all"]
OPTIONS = {"limit": None, "centre": False}
LAYERS = list(bench.CHILE)
# Chance that a person takes an unrelated side in a topic. The tenth and the fifth were added after
# seeing the first results, to find the smallest separation that the test would notice.
WORLDS = {"shared": 0.0, "tenth": 0.1, "fifth": 0.2, "half": 0.5, "separate": 1.0}
CASES = [(w, "measured") for w in WORLDS] + [("shared", "clean"), ("separate", "clean")]
FIDELITY = (0.7, 0.75, 0.8, 0.85, 0.9, 1.0)  # chance that a sign follows the sides
REPS = 12
SHUFFLES = 3
WORKERS = 10  # one thread each


def edges():
    """One sign per pair, article and headline layer, as in experiment 06."""
    if not FILE.exists():
        e = relations()
        e = e[e.layer.notna() & (e.sign != 0)]
        e[["i", "j"]] = np.sort(e[["from_aid", "to_aid"]].to_numpy(int), axis=1)
        e["window"] = e.period.str[:4].astype(int) // 2 * 2
        g = e.groupby(["window", "layer", "article_id", "i", "j"])
        e = pd.DataFrame({"sign": np.sign(g.sign.sum()), "near": g.near.any()}).reset_index()
        e = e[e.sign != 0]
        e["group"] = pd.factorize(e.pop("article_id"))[0]
        ids = np.unique(e[["i", "j"]])
        e["i"], e["j"] = np.searchsorted(ids, e.i), np.searchsorted(ids, e.j)
        e.reset_index(drop=True).to_parquet(FILE, index=False)
        FILE.chmod(0o600)
    return pd.read_parquet(FILE)


def votes(e, order=0):
    """Layers of each window. An edge is an item with two votes whose product is its sign.

    The clusters among the features depend on the order of the actors, which moves the AUC by half
    a point. Each order is therefore used with the real topics and with the shuffled ones.
    """
    code = np.random.default_rng([5, order]).permutation(max(e.i.max(), e.j.max()) + 1)
    e = e.assign(i=code[e.i], j=code[e.j])
    out = []
    for w, part in e.groupby("window"):
        layers = {}
        for k, g in part.groupby("layer"):
            item, one = np.arange(len(g)), np.ones(len(g), int)
            layers[k] = bench.Votes(
                np.r_[item, item],
                np.r_[g.i, g.j],
                np.r_[one, g.sign],
                np.r_[g.group, g.group],
            )
        out.append((str(w), layers))
    return offset(out)


def offset(source):
    """Items must differ between layers of a window, since layers are pooled."""
    for _, layers in source:
        start = 0
        for k, v in layers.items():
            layers[k] = bench.replace(v, item=v.item + start)
            start += len(v) // 2
    return source


def cells(source, seed=0, scope="new"):
    """AUC of each layer and window, by default on unseen pairs, with real topics (seed 0) or shuffled ones."""
    rng = np.random.default_rng([11, seed])
    now, data = None, []
    for window, after in source:
        if now:
            train = models.perturb(now, "topics", 1, False, rng) if seed else now
            part = models.pairs(train, after, OPTIONS, rng, scope, bench.frame(now))
            if part is not None:
                data.append((window, part))
        now = after
    rng, out = np.random.default_rng(8), {}
    for t in range(2, len(data)):
        window, test = data[t]
        s = models.fit(CONFIG, models.past(data, t), rng)(test)
        for target, g in test.groupby("target"):
            out[window, target] = bench.auc(g.y.to_numpy(), s[g.index])
    return pd.Series(out)


def sides(e):
    """One side per person from the leading axis of the whole network."""
    n = max(e.i.max(), e.j.max()) + 1
    net = np.zeros((n, n), np.float32)
    np.add.at(net, (e.i.to_numpy(), e.j.to_numpy()), e.sign.to_numpy())
    net += net.T
    d = np.abs(net).sum(axis=0)
    d = 1 / np.sqrt(d + d.mean())
    vector = bench.eigsh(net * d[:, None] * d, k=1, which="LA", v0=np.ones(n))[1][:, 0]
    return np.where(vector > 0, 1, -1)


def simulate(e, camp, confusion, own, fidelity, rng):
    """New signs over the same relations. The label stays, the true topic is drawn from it."""
    names = list(confusion.columns)
    label = e.layer.map({k: n for n, k in enumerate(confusion.index)}).to_numpy()
    steps = confusion.to_numpy().cumsum(axis=1)
    topic = (rng.random(len(e))[:, None] > steps[label]).sum(axis=1).clip(max=len(names) - 1)
    side = np.tile(camp, (len(names), 1))
    for row in side:
        moved = rng.random(len(camp)) < own
        row[moved] = rng.permutation(camp)[moved]
    sign = side[topic, e.i] * side[topic, e.j]
    return e.assign(sign=np.where(rng.random(len(e)) < fidelity, sign, -sign))


@lru_cache(1)
def base():
    e = edges()
    return e, sides(e)


def job(task):
    """Mean AUC with real topics, or the gain over shuffled ones when shuffles are asked for."""
    kind, world, labels, fidelity, seed, shuffles, confusion = task
    e, camp = base()
    if kind == "simulated":
        rng = np.random.default_rng([707, seed])
        e = simulate(e, camp, confusion, WORLDS[world], fidelity, rng)
    elif kind == "near":
        e = e[e.near]
    # The labels column of an observed run holds which pairs are evaluated.
    scope, pairs = labels if labels in ("new", "all") else "new", []
    for order in range(1, max(shuffles, 1) + 1):
        source = votes(e, order)
        real = cells(source, scope=scope)
        pairs.append(
            (real.mean(), (real - cells(source, order, scope)).mean() if shuffles else np.nan)
        )
    auc, gain = np.array(pairs).T
    return {
        "kind": kind, "world": world, "labels": labels, "fidelity": fidelity, "seed": seed,
        "auc": auc.mean(), "cells": len(real), "gain": gain.mean(),
        "gain_min": gain.min(), "gain_max": gain.max(),
    }  # fmt: skip


def calibrate(runs, target):
    """Fidelity that reproduces the observed AUC, or the highest one when it is out of reach."""
    runs = runs.sort_values("fidelity")
    curve = np.maximum.accumulate(runs.auc.to_numpy())
    return float(np.interp(target, curve, runs.fidelity))


def main():
    began = time.time()
    dirty = pd.read_csv(OUT / "topic-confusion.csv", index_col=0)
    dirty = dirty.div(dirty.sum(axis=1), axis=0).loc[LAYERS]
    clean = pd.DataFrame(np.eye(len(LAYERS)), LAYERS, LAYERS)
    tables = {"clean": clean, "measured": dirty}
    base()
    with ProcessPoolExecutor(WORKERS) as pool:
        seen = [(k, "", s, 0, 0, 12, None) for k in ("observed", "near") for s in ("new", "all")]
        observed = pd.DataFrame(pool.map(job, seen))
        grid = [
            ("simulated", w, k, f, 1000, 0, tables[k]) for w, k in CASES for f in FIDELITY
        ]  # fmt: skip
        tuned = pd.DataFrame(pool.map(job, grid))
        level = {
            key: calibrate(g, observed.auc[0]) for key, g in tuned.groupby(["world", "labels"])
        }
        tasks = [
            ("simulated", w, k, level[w, k], s, SHUFFLES, tables[k])
            for w, k in CASES for s in range(REPS)
        ]  # fmt: skip
        runs = pd.DataFrame(pool.map(job, tasks))
    g = runs.groupby(["world", "labels"])
    table = g.agg(fidelity=("fidelity", "first"), auc=("auc", "mean"), gain=("gain", "mean"))
    table["gain_p05"], table["gain_p95"] = g.gain.quantile(0.05), g.gain.quantile(0.95)
    table["reps"] = g.size()
    observed = observed.rename(columns={"labels": "pairs"})
    seen = observed.set_index(["kind", "pairs"])[["auc", "cells", "gain", "gain_min", "gain_max"]]
    seen.to_csv(OUT / "integration-observed.csv", float_format="%.4f")
    table.to_csv(OUT / "integration-simulated.csv", float_format="%.4f")
    print(seen.round(4).to_string(), "\n", table.round(4).to_string())
    print(f"{time.time() - began:.0f} s")


if __name__ == "__main__":
    main()

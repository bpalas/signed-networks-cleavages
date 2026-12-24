"""Forecast the next layer from its own past and from another layer's past."""

import argparse
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.df4_degrees import sweep
from scripts.df4_margins import VARIANTS, fit, project, step
from scripts.df4_profile import inputs, senate
from scripts.un_transfer import holm


def forecasts(other, own):
    ids = np.flatnonzero((other != 0) & (own != 0))
    i, j = np.triu_indices(len(ids), 1)
    u, v = ids[i], ids[j]
    return u, v, np.stack([z[u] * z[v] for z in (other, own)])


def evaluate(graph, forecasts):
    u, v, pred = forecasts
    y = np.sign(graph[u, v])
    valid = y != 0
    if not valid.any():
        raise ValueError("no held pairs")
    return (pred[:, valid] == y[valid]).mean(axis=1), valid.sum()


def trace(held, predictors, seed, size, sweeps, votes):
    """One common reversible path for both predictors, including the observed state."""
    rng = np.random.default_rng(seed)
    idx = rng.integers(size)
    scores = np.empty((size, len(predictors), 2))
    counts = np.empty((size, len(predictors)), int)

    def measure(x, pos):
        graphs = project(x) if votes else x[None]
        for k, (g, f) in enumerate(zip(graphs, predictors, strict=True)):
            scores[pos, k], counts[pos, k] = evaluate(g, f)

    measure(held, idx)
    for direction, n in [(-1, idx), (1, size - 1 - idx)]:
        state = held.copy()
        for offset in range(1, n + 1):
            if votes:
                step(state, rng, sweeps)
            else:
                for _ in range(sweeps):
                    sweep(state, rng)
            measure(state, idx + direction * offset)
    return scores, counts, idx


def panels():
    votes, _ = senate()
    yield "senate", VARIANTS, votes
    for name, d in inputs("chile"):
        d = d[d.topic.isin(["pensions", "security"])]
        ids = np.union1d(d.u, d.v)
        matrices = {}
        for key, x in d.groupby(["t", "topic"]):
            g = np.zeros((len(ids), len(ids)), dtype=np.int8)
            u, v = np.searchsorted(ids, x.u), np.searchsorted(ids, x.v)
            g[u, v] = g[v, u] = x.value.to_numpy()
            np.fill_diagonal(g, 0)
            matrices[key] = g
        yield "chile", (name,), matrices


def statistics(scores, idx):
    cross, own = scores.T
    gain = cross - own
    return {
        "cross": cross[idx],
        "own": own[idx],
        "gain": gain[idx],
        "cross_excess": cross[idx] - cross.mean(),
        "gain_excess": gain[idx] - gain.mean(),
        "cross_p": (cross >= cross[idx] - 1e-12).mean(),
        "gain_p": (gain >= gain[idx] - 1e-12).mean(),
        "distinct_cross": len(np.unique(cross)),
        "distinct_gain": len(np.unique(gain.round(12))),
    }


def run(dataset, variants, matrices, size=800, sweeps=4, base_seed=11000):
    votes = dataset == "senate"
    topics = sorted({k for t, k in matrices})
    if len(topics) != 2:
        raise ValueError("expected two layers")
    for prev, now in pairwise(sorted({t for t, k in matrices})):
        past = {k: matrices[prev, k] for k in topics}
        labels = {k: fit(project(x) if votes else x[None], variants) for k, x in past.items()}
        for h, target in enumerate(topics):
            source = topics[1 - h]
            held = matrices[now, target]
            predictors = [
                forecasts(a, b) for a, b in zip(labels[source], labels[target], strict=True)
            ]
            seed = base_seed + 2 * int(prev) + h
            scores, counts, idx = trace(held, predictors, seed, size, sweeps, votes)
            graphs = project(held) if votes else held[None]
            for k, variant in enumerate(variants):
                a, b = labels[source][k], labels[target][k]
                common = (a != 0) & (b != 0)
                u, v, pred = predictors[k]
                y = np.sign(graphs[k, u, v])
                yield {
                    "dataset": dataset,
                    "variant": variant,
                    "start": prev,
                    "end": now,
                    "source": source,
                    "target": target,
                    "seed": seed,
                    "size": size,
                    "sweeps": sweeps,
                    "actors": common.sum(),
                    "agree": 0.5 + abs(np.mean(a[common] * b[common])) / 2,
                    "pairs": counts[idx, k],
                    "available": np.count_nonzero(np.triu(graphs[k], 1)),
                    "negative": (y < 0).sum(),
                    "disagreements": ((pred[0] != pred[1]) & (y != 0)).sum(),
                    **statistics(scores[:, k, :], idx),
                }


def summarize(rows):
    keys = ["dataset", "start", "end", "source", "target"]
    group = rows.groupby(keys)
    if not group.variant.nunique().eq(2).all() or not group.size().eq(2).all():
        raise ValueError("missing or duplicate variant")
    out = group.agg(
        cross_excess=("cross_excess", "min"),
        gain_min=("gain", "min"),
        gain_max=("gain", "max"),
        cross_p=("cross_p", "max"),
        gain_p=("gain_p", "max"),
    ).reset_index()
    for k in ["cross", "gain"]:
        out[k + "_holm"] = holm(out[k + "_p"].to_numpy())
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--sensitivity", action="store_true")
    args = p.parse_args()
    folder = args.out
    settings = {"sweeps": 8, "base_seed": 31000} if args.sensitivity else {}
    folder.mkdir(parents=True, exist_ok=False)
    frames = []
    for dataset, names, data in panels():
        frame = pd.DataFrame(run(dataset, names, data, **settings))
        print(
            frame[
                ["variant", "start", "source", "pairs", "disagreements", "cross", "own", "gain_p"]
            ].to_string(index=False),
            flush=True,
        )
        frames.append(frame)
    rows = pd.concat(frames, ignore_index=True)
    rows.to_csv(folder / "directional-units.csv", index=False, float_format="%.9g")
    summarize(rows).to_csv(folder / "directional-summary.csv", index=False, float_format="%.9g")

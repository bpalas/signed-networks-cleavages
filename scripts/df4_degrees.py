"""Fixed signed degrees on a pooled, held-out Chile layer."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.df4_margins import fit
from scripts.df4_profile import inputs, partial_conjunction


def sweep(a, rng):
    """Trade between matched actors across a random cut; update both directions."""
    order = rng.permutation(len(a))
    cut = 2 * (len(a) // 4)
    left, right = order[:cut], order[cut:]
    u, v = left[::2], left[1::2]
    row, col = np.nonzero(a[np.ix_(u, right)] * a[np.ix_(v, right)] == -1)
    if not len(row):
        return
    # Uniformly permute the signs within each matched pair's opposite neighbors.
    j = right[col]
    values = a[u[row], j]
    shuffled = values[np.lexsort((rng.random(len(row)), row))]
    a[u[row], j] = a[j, u[row]] = shuffled
    a[v[row], j] = a[j, v[row]] = -shuffled


def walk(a, z, size, sweeps, seed):
    rng = np.random.default_rng(seed)
    idx = rng.integers(size)
    i, j = np.nonzero(np.triu(a, 1))
    pred = z[i] * z[j]
    valid = pred != 0
    pred, i, j = pred[valid], i[valid], j[valid]
    if not len(pred):
        raise ValueError("no assigned pairs")
    scores = np.empty(size)
    scores[idx] = (pred == a[i, j]).mean()
    moved = np.zeros(size)
    for direction, steps in [(-1, idx), (1, size - 1 - idx)]:
        state = a.copy()
        for k in range(1, steps + 1):
            for _ in range(sweeps):
                sweep(state, rng)
            pos = idx + k * direction
            signs = state[i, j]
            scores[pos] = (pred == signs).mean()
            moved[pos] = (signs != a[i, j]).mean()
    obs = scores[idx]
    return {
        "observed": obs,
        "pairs": len(i),
        "reference": scores.mean(),
        "excess": obs - scores.mean(),
        "p": (scores >= obs - 1e-12).mean(),
        "distinct": len(np.unique(scores)),
        "mean_changed": moved.mean(),
    }


def run():
    refs = (
        pd.read_csv("docs/research/profile-units.csv")
        .query("clause=='cl2'")
        .set_index(["network_id", "unit"])
    )
    for name, d in inputs("chile"):
        ids = np.union1d(d.u, d.v)
        layers = {}
        for topic, table in d.groupby("topic"):
            a = np.zeros((len(ids), len(ids)))
            i, j = np.searchsorted(ids, table.u), np.searchsorted(ids, table.v)
            np.add.at(a, (i, j), table.value.to_numpy())
            np.fill_diagonal(a, 0)
            layers[topic] = a + a.T
        for h, (topic, a) in enumerate(layers.items()):
            train = sum(x for k, x in layers.items() if k != topic)
            z = fit(train[None], ("train",))[0]
            ref = refs.loc[(name, topic)]
            for sweeps in (2, 4):
                seed = 5100 + 100 * sweeps + h
                row = walk(np.sign(a).astype(np.int8), z, 400, sweeps, seed)
                if abs(row["observed"] - ref.obs) > 5.1e-6:
                    raise ValueError(f"Mismatch for {name} {topic}: {row['observed']} vs {ref.obs}")
                yield {
                    "variant": name,
                    "topic": topic,
                    "size": 400,
                    "sweeps": sweeps,
                    "seed": seed,
                    "edge_excess": ref.excess,
                    **row,
                }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = pd.DataFrame(run())
    rows.to_csv(args.output, index=False, float_format="%.9g")
    print(partial_conjunction(rows.groupby("topic").p.max()))

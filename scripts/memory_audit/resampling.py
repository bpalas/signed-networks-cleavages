"""Sensitivity to actor composition, conditional on the trained predictors."""

import numpy as np
import pandas as pd

from scripts.chile_v5 import score

from . import PAIR, TWO, ba


def draws(panel, seed, reps=9999):
    rng = np.random.default_rng(seed)
    perm = np.tile(panel.z.to_numpy(np.int8), (reps, 1))
    for positions in panel.groupby("strata").indices.values():
        perm[:, positions] = rng.permuted(perm[:, positions], axis=1)
    return perm


def evaluate(test, panel, permutations):
    i, j = (panel.index.get_indexer(test[name]) for name in PAIR)
    y = test.sign.to_numpy()
    obs = ba(test["axis"].to_numpy(), y)
    ref = np.concatenate([score(z, i, j, y) for z in np.array_split(permutations, 20)])
    return {
        "pairs": len(y),
        "positive": (y > 0).sum(),
        "negative": (y < 0).sum(),
        "axis": obs,
        "rate": ba(test.rate.to_numpy(), y),
        "triad": ba(test.triad.to_numpy(), y),
        "reference": ref.mean(),
        "p": (1 + (ref >= obs - 1e-12).sum()) / (1 + len(ref)) if np.isfinite(obs) else 1.0,
    }


def reweight(tests, seed, reps):
    """Share actor weights over cells and predictors. First row is unweighted."""
    rng = np.random.default_rng(seed)
    actors = np.unique(np.concatenate([t[PAIR].to_numpy() for t in tests]))
    data = []
    for test in tests:
        i, j = np.searchsorted(actors, test[PAIR].to_numpy().T)
        y = test.sign.to_numpy()
        if not ((y > 0).any() and (y < 0).any()):
            raise ValueError("Both signs are required for actor reweighting")
        pred = test[["axis", "rate", "triad"]].to_numpy()
        data.append((i, j, y, pred * y[:, None] / 2 + 0.5))
    blocks = []
    for k in range(0, reps, 250):
        weights = rng.exponential(size=(min(250, reps - k), len(actors)))
        if k == 0:
            weights = np.vstack([np.ones(len(actors)), weights])
        scores = []
        for i, j, y, indicators in data:
            w = weights[:, i] * weights[:, j]
            scores.append(
                sum(
                    (w[:, y == s] @ indicators[y == s]) / w[:, y == s].sum(1)[:, None]
                    for s in (1, -1)
                )
                / 2
            )
        blocks.append(np.stack(scores, axis=1))
    return np.concatenate(blocks, axis=0)


def intervals(test, seed):
    x = reweight([test], seed, 5000)[:, 0, :]
    row = {}
    for name, other in [("rate", x[:, 1]), ("triad", x[:, 2])]:
        gain = x[:, 0] - other
        row[f"{name}_gain"] = gain[0]
        row[f"{name}_low"], row[f"{name}_high"] = np.quantile(gain[1:], [0.025, 0.975])
    return row


def joint(cells):
    """Four equally weighted adjacent windows × topics, excluding the long horizon."""
    tests = [test for (start, end, _), test in cells.items() if end - start == 4]
    topics = np.array([t for start, end, t in cells if end - start == 4])
    matrix = reweight(tests, 442075, 10000)
    rows = []
    for selection in ["adjacent", *TWO]:
        subset = matrix if selection == "adjacent" else matrix[:, topics == selection]
        means = subset.mean(axis=1)
        for measure, x in [
            ("axis", means[:, 0]),
            ("rate", means[:, 1]),
            ("triad", means[:, 2]),
            ("gap_rate", means[:, 0] - means[:, 1]),
            ("gap_triad", means[:, 0] - means[:, 2]),
            ("min_gap_rate", (subset[:, :, 0] - subset[:, :, 1]).min(axis=1)),
        ]:
            low, high = np.quantile(x[1:], [0.025, 0.975])
            rows.append(
                {
                    "selection": selection,
                    "measure": measure,
                    "value": x[0],
                    "low": low,
                    "high": high,
                }
            )
    return pd.DataFrame(rows)

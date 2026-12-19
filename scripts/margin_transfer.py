"""Conditional tests for held-topic transfer at fixed voter and decision totals."""

import numpy as np
import pandas as pd

from scripts.un_transfer import adjacency, blocks, consensus, fit, holm, projector, sensitivities
from scripts.vote_replication import panels, supreme_court, united_nations


def trade(x, a, b, rng):
    """Uniformly redistribute opposite votes across two decisions, holding margins fixed."""
    u, v = x[:, a], x[:, b]
    rows = np.flatnonzero(u * v == -1)
    if len(rows) > 1:
        choices = rng.permutation(u[rows])
        u[rows] = choices
        v[rows] = -choices


def path(pred, votes, seed, size=4000, weights=None, *, statistic=None):
    """Serial random-position Monte Carlo test for a reversible transition."""
    rng = np.random.default_rng(seed)
    index = rng.integers(size)

    def score(x):
        if statistic is not None:
            return statistic(x)
        same, diff, _ = sensitivities(pred, x)
        scores = (same + diff) / 2
        if weights is None:
            return scores.mean(axis=1)
        return np.average(scores, axis=1, weights=weights)

    draws = np.empty((size, len(pred)))
    draws[index] = score(votes)
    m = votes.shape[1]
    if m < 2:
        return np.tile(draws[index], (size, 1)), index
    # One unit of Markov time between positions is m random column pairs.
    for direction, steps in [(-1, index), (1, size - index - 1)]:
        x = votes.copy()
        pairs = rng.integers([m, m - 1], size=(steps, m, 2))
        pairs[:, :, 1] += pairs[:, :, 1] >= pairs[:, :, 0]
        for j, batch in enumerate(pairs, 1):
            for a, b in batch:
                trade(x, a, b, rng)
            draws[index + direction * j] = score(x)
    return draws, index


def assess(dataset, year, topic, forecasts, votes, seed):
    valid = (
        (votes == 1).any(axis=0) & (votes == -1).any(axis=0) & (np.isfinite(votes).sum(axis=0) >= 3)
    )
    pred = np.array(forecasts)
    x = votes[:, valid]
    if x.shape[1]:
        minority = np.minimum((x == 1).sum(axis=0), (x == -1).sum(axis=0))
        broad = 3 * minority >= np.isfinite(x).sum(axis=0)
        same, diff, _ = sensitivities(pred, x)
        scores = (same + diff) / 2
        draws, idx = path(pred, x, seed)
    for j, side in enumerate(pred):
        row = {
            "source": dataset,
            "year": year,
            "topic": topic,
            "method": ["current", "lagged"][j],
            "actors": len(side),
            "smaller_camp": min((side > 0).sum(), (side < 0).sum()),
            "eligible": votes.shape[1],
            "evaluated": x.shape[1],
        }
        if x.shape[1]:
            observed = draws[idx, j]
            row.update(
                broad=broad.sum(),
                score=observed,
                broad_score=scores[j, broad].mean() if broad.any() else np.nan,
                narrow_score=scores[j, ~broad].mean() if (~broad).any() else np.nan,
                reference=draws[:, j].mean(),
                excess=observed - draws[:, j].mean(),
                sd=draws[:, j].std(),
                p=(draws[:, j] >= observed - 1e-12).mean(),
            )
        yield row


def predict(tables):
    return consensus(sum(projector(adjacency(x)) for x in tables))


def run():
    data = blocks(united_nations(1990, 2019, whole=True))
    topics = sorted({t for _, t in data})
    for year in range(1995, 2020, 5):
        for i, target in enumerate(topics):
            others = [t for t in topics if t != target]
            actors, now, _, _ = fit(data, year, others)
            lag = predict([data[year - 5, t].reindex(actors).to_numpy(float) for t in others])
            test = data[year, target].reindex(actors).to_numpy(float)
            yield from assess("UN", year, target, [now[0], lag], test, year * 10 + i)
    topics, layers, _ = panels(supreme_court())
    for period, year in enumerate([1995, 2000]):
        for i, target in enumerate(topics):
            forecasts = [
                predict([pair[t] for j, pair in enumerate(layers) if j != i])
                for t in range(period, -1, -1)
            ]
            yield from assess(
                "SCOTUS", year, target, forecasts, layers[i][period], 50000 + year * 10 + i
            )


if __name__ == "__main__":
    frame = pd.DataFrame(run())
    for _, group in frame.groupby(["source", "method"]):
        frame.loc[group.index, "holm"] = holm(group.p.fillna(1))
    print(frame.to_csv(index=False, float_format="%.8f"), end="")

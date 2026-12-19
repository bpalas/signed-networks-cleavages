"""Held-topic, contemporaneous agreement prediction on UN roll calls."""

import numpy as np
import pandas as pd

from scripts.vote_replication import axes, project, united_nations

WEIGHTS = (0, 0.25, 0.5, 1)
REPS = 1999


def blocks(data):
    if (
        data.groupby("unres").event.nunique().max() != 1
        or data.groupby("event").topic.nunique().max() != 1
    ):
        raise ValueError("Resolution or vote shared between layers")
    return {
        (year, topic): x.pivot(index="actor", columns="event", values="choice")
        for (year, topic), x in data.groupby([data.year // 5 * 5, "topic"])
    }


def adjacency(votes):
    x = project(votes[:, np.isfinite(votes).any(axis=0)])
    a = x.T @ x
    np.fill_diagonal(a, 0)
    return a


def axis(a):
    active = abs(a).sum(axis=0) > 1e-10
    out = np.zeros(len(a))
    if active.sum() >= 3:
        out[active] = axes(a[np.ix_(active, active)], regularized_only=True)[0]
    return out


def projector(a):
    x = axis(a)
    if not np.linalg.norm(x):
        raise ValueError("No source axis")
    return np.outer(x, x) / (x @ x)


def consensus(q):
    values, vectors = np.linalg.eigh(q)
    if values[-1] - values[-2] < 1e-9:
        raise ValueError("Ambiguous consensus")
    return side(vectors[:, -1])


def side(scores):
    return np.where(abs(scores) < 1e-10, 0, np.sign(scores))


def fit(data, year, sources):
    # The held topic cannot influence eligibility, features, or strata.
    tables = [data[t, j] for t in (year, year - 5) for j in sources]
    coverage = pd.concat([x.notna().mean(axis=1) for x in tables], axis=1).fillna(0)
    actors = coverage.index[coverage.min(axis=1) >= 0.25]
    votes = [x.reindex(actors).to_numpy(float) for x in tables]
    graphs = list(map(adjacency, votes))
    n = len(sources)
    now = sum(map(projector, graphs[:n]))
    prev = sum(map(projector, graphs[n:]))
    current = np.hstack(votes[:n])
    turnout = np.isfinite(current).mean(axis=1)
    yes = (np.nanmean(current, axis=1) + 1) / 2
    strata = 10 * np.minimum((yes * 10).astype(int), 9) + (turnout >= 0.75)
    return actors, [consensus(now + w * prev) for w in WEIGHTS], side(axis(sum(graphs[:n]))), strata


def sensitivities(pred, votes):
    """Rows of predictions by vote. Undecided pair forecasts receive half credit."""
    yes = (votes == 1).astype(float)
    no = (votes == -1).astype(float)
    ny, nn = yes.sum(axis=0), no.sum(axis=0)
    agree = ny * (ny - 1) + nn * (nn - 1)
    valid = (ny * nn > 0) & (agree > 0)
    if not valid.any():
        raise ValueError("No evaluable votes")
    y, n = pred @ yes, pred @ no
    within = y * y + n * n - (pred**2) @ (yes + no)
    hit_same = 0.5 + 0.5 * within[:, valid] / agree[valid]
    hit_diff = 0.5 - 0.5 * (y * n)[:, valid] / (ny * nn)[valid]
    return hit_same, hit_diff, valid


def tune(data, sources):
    scores = []
    for year in (1985, 1990):
        for target in sources:
            actors, pred, _, _ = fit(data, year, [s for s in sources if s != target])
            held = data[year, target].reindex(actors).to_numpy(float)
            a, b, _ = sensitivities(np.array(pred), held)
            scores.append(((a + b) / 2).mean(axis=1))
    return WEIGHTS[np.argmax(np.mean(scores, axis=0))]


def permute(rng, pred, strata):
    out = np.tile(pred, (REPS, 1))
    for group in np.unique(strata):
        mask = strata == group
        out[:, mask] = rng.permuted(out[:, mask], axis=1)
    return out


def pairs(x):
    counts = np.isfinite(x).sum(axis=0)
    return (counts * (counts - 1) // 2).sum()


def evaluate(data, target, sources, seed):
    if target in sources:
        raise ValueError("Held topic in training data")
    weight = tune(data, sources)
    actors, pred, pooled, strata = fit(data, 1995, sources)
    history = side(axis(adjacency(data[1990, target].reindex(actors).to_numpy(float))))
    test = data[1995, target]
    votes = test.reindex(actors).to_numpy(float)
    rng = np.random.default_rng(seed)
    methods = ["primary", "pooled", "temporal", "history"]
    forecasts = np.vstack(
        [
            pred[0],
            pooled,
            pred[WEIGHTS.index(weight)],
            history,
            permute(rng, pred[0], np.zeros(len(actors))),
            permute(rng, pred[0], strata),
        ]
    )
    a, b, valid = sensitivities(forecasts, votes)
    by_vote = (a + b) / 2
    scores = by_vote.mean(axis=1)
    result = {
        "topic": target,
        "countries": len(actors),
        "resolutions": len(test.columns),
        "evaluated": valid.sum(),
        "pair_votes": pairs(votes[:, valid]),
        "coverage": pairs(votes[:, valid]) / pairs(test.to_numpy(float)),
        "history_coverage": pairs(votes[history != 0][:, valid]) / pairs(votes[:, valid]),
        "past_weight": weight,
        "agreement": a[0].mean(),
        "disagreement": b[0].mean(),
        **dict(zip(methods, scores[:4], strict=True)),
    }
    # Exploratory diagnostics added after the primary run.
    minority = np.minimum((votes == 1).sum(axis=0), (votes == -1).sum(axis=0))[valid]
    keep = minority >= 5
    result["minority5_n"] = keep.sum()
    for i in (0, 3):
        result["minority5_" + methods[i]] = by_vote[i, keep].mean() if keep.any() else np.nan
    current = np.hstack([data[1995, j].reindex(actors).to_numpy(float) for j in sources])
    tendency = np.nanmean(current, axis=1)
    small = min((pred[0] > 0).sum(), (pred[0] < 0).sum())
    # Randomize cutoff ties, keeping the same size of the smaller camp.
    order = np.argsort(tendency + rng.random((200, len(actors))) * 1e-10, axis=1)
    baseline = np.ones(order.shape)
    np.put_along_axis(baseline, order[:, :small], -1, axis=1)
    same, diff, _ = sensitivities(baseline, votes)
    result["yes_rate"] = ((same + diff) / 2).mean()
    for name, null in zip(["free", "stratified"], np.split(scores[4:], 2), strict=True):
        result[name + "_mean"] = null.mean()
        result["p_" + name] = (1 + (null >= scores[0] - 1e-12).sum()) / (1 + REPS)
    return result


def holm(p):
    order = np.argsort(p)
    adjusted = np.maximum.accumulate(np.asarray(p)[order] * np.arange(len(p), 0, -1))
    return np.minimum(1, adjusted[np.argsort(order)])


if __name__ == "__main__":
    data = blocks(united_nations(1980, 1999, whole=True))
    topics = sorted({t for _, t in data})
    frame = pd.DataFrame(
        evaluate(data, t, [s for s in topics if s != t], 428 + i) for i, t in enumerate(topics)
    )
    for name in ("free", "stratified"):
        frame["holm_" + name] = holm(frame["p_" + name])
    print(frame.to_csv(index=False, float_format="%.6f"), end="")

"""Neutral-aware community recovery and prospective agreement prediction."""

import numpy as np
import pandas as pd

from scripts.panel_topics import CACHE, OUT
from scripts.un_transfer import axis, side

METHODS = ("axis", "axis20", "pcd10", "pcd35")
FAMILIES = ("pooled", "kmeans", "lsa", "nmf", "lda")


def pcd(a, init, penalty):
    """Best response for two blocks, alpha 1, beta=penalty/n, neutral label 0."""
    z = init.astype(float).copy()
    h = a @ z
    counts = [0, int((z > 0).sum()), int((z < 0).sum())]
    beta = penalty / len(z)
    rng = np.random.default_rng(54)
    for _ in range(50):
        moved = False
        for i in rng.permutation(len(z)):
            old = int(z[i])
            counts[old] -= 1
            plus = h[i] - beta * (2 * counts[1] + 1)
            minus = -h[i] - beta * (2 * counts[-1] + 1)
            best = 1 if plus > minus else -1
            if max(plus, minus) <= 0:
                best = 0
            gains = (0, plus, minus)
            if gains[best] > gains[old] + 1e-12:
                h += (best - old) * a[i]
                z[i] = best
                moved = True
            counts[int(z[i])] += 1
        if not moved:
            break
    return z


def communities(graph):
    out = {m: np.zeros(len(graph)) for m in METHODS}
    degree = np.abs(graph).sum(axis=1)
    active = degree > 1e-10
    if active.sum() < 3:
        return out
    a = graph[np.ix_(active, active)] / degree[active].mean()
    try:
        x = axis(a)
    except ValueError as exc:
        if "Unidentified axis" not in str(exc):
            raise
        return out
    z = side(x)
    out["axis"][active] = z
    out["axis20"][active] = np.where(abs(x) <= np.quantile(abs(x), 0.2), 0, z)
    for method, beta in [("pcd10", 0.1), ("pcd35", 0.35)]:
        out[method][active] = pcd(a, z, beta)
    return out


def graph_for(x, include):
    valid = np.isfinite(x) & (include | (x != 0))
    means = np.where(valid, x, 0).sum(axis=1) / np.maximum(valid.sum(axis=1), 1)
    residual = np.where(valid, x - means[:, None], 0)
    residual[:, valid.sum(axis=0) < 5] = 0
    graph = residual.T @ residual
    np.fill_diagonal(graph, 0)
    return graph


def evaluate(votes, z):
    """Sum products over unordered pairs exactly, without enumerating every pair."""
    yes, no = votes == 1, votes == -1

    def counts(mask):
        return mask.sum(axis=1, dtype=float)

    a, b = counts(yes), counts(no)
    c, d = counts(yes & (z != 0)), counts(no & (z != 0))
    sy, sn = yes @ z, no @ z
    same = (a * (a - 1) + b * (b - 1)) / 2
    opp = a * b
    same_pred = (c * (c - 1) + d * (d - 1)) / 2
    opp_pred = c * d
    agree = (sy * sy + sn * sn - c - d) / 2
    with np.errstate(divide="ignore", invalid="ignore"):
        score = 0.5 + 0.25 * (agree / same - sy * sn / opp)
        conditional = 0.5 + 0.25 * (agree / same_pred - sy * sn / opp_pred)
        coverage = (same_pred + opp_pred) / (same + opp)
    ok = (same > 0) & (opp > 0)
    return np.where(ok[:, None], np.column_stack([score, conditional, coverage]), np.nan)


def intervals(change, months):
    g = (
        pd.DataFrame({"delta": change, "month": months})
        .dropna()
        .groupby("month")
        .delta.agg(["sum", "size"])
    )
    take = np.random.default_rng(55).integers(len(g), size=(1999, len(g)))
    v = g["sum"].to_numpy()[take].sum(1) / g["size"].to_numpy()[take].sum(1)
    return len(g), *np.quantile(v, [0.025, 0.975])


def predict(events, x):
    train = (events.part == "train").to_numpy()
    for family in FAMILIES:
        topics = np.zeros(len(events), int) if family == "pooled" else events[family].to_numpy()
        for include in (False, True):
            stats = {m: np.full((len(events), 3), np.nan) for m in METHODS}
            for t in np.unique(topics[~train]):
                fit = train & (topics == t)
                holdout = ~train & (topics == t)
                models = communities(graph_for(x[fit], include))
                for m, z in models.items():
                    stats[m][holdout] = evaluate(x[holdout], z)
            for m, v in stats.items():
                yield (family, "midpoint" if include else "omit", m), v


def benchmark(name):
    events = pd.read_parquet(CACHE / f"{name}-events.parquet")
    x = np.load(CACHE / f"{name}-votes.npy")
    valid = (events.part == "validation").to_numpy()
    test = (events.part == "test").to_numpy()
    predictions = dict(predict(events, x))
    val = {k: np.nanmean(v[valid, 0]) for k, v in predictions.items()}
    winners = [
        max([k for k in val if (k[0] == "pooled") == pool], key=val.get) for pool in (True, False)
    ]
    rows = []
    for (f, a, m), v in predictions.items():
        score, conditional, coverage = v[test].T
        rows.append(
            {
                "dataset": name,
                "family": f,
                "abstention": a,
                "algorithm": m,
                "selected": (f, a, m) in winners,
                "validation": val[f, a, m],
                "test": np.nanmean(score),
                "events": np.isfinite(score).sum(),
                "coverage": np.nanmean(coverage),
                "conditional": np.nanmean(conditional)
                if np.isfinite(conditional).any()
                else np.nan,
                "conditional_n": np.isfinite(conditional).sum(),
            }
        )
    baseline, model = [predictions[k][test, 0] for k in winners]
    delta = model - baseline
    n, low, high = intervals(delta, events.date.str[:7].to_numpy()[test])
    return rows, {
        "dataset": name,
        "months": n,
        "topic_minus_pooled": np.nanmean(delta),
        "low": low,
        "high": high,
    }


if __name__ == "__main__":
    rows, comparisons = [], []
    for name in ("un", "ep"):
        table, cmp = benchmark(name)
        rows.extend(table)
        comparisons.append(cmp)
        print(pd.DataFrame(table).query("selected").to_string(index=False), cmp, flush=True)
    pd.DataFrame(rows).to_csv(OUT / "communities.csv", index=False, float_format="%.8f")
    pd.DataFrame(comparisons).to_csv(OUT / "differences.csv", index=False, float_format="%.8f")

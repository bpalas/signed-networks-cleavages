"""How many votes reveal the division that a new issue activates, and whose votes?

Exploratory follow-up of text_axis, written after its result: text only helps with repeated issues.
Rules fixed before looking at any score:

- Only `novel` items, without a near copy among the training texts.
- The votes of an item are its mean plus the position of each actor on past axes. The weights of
  those axes have a Gaussian prior learnt from past items, so a few votes update it in closed form.
- In every draw a random half of the actors is only used to evaluate, at most 150 of them. The
  revealed votes come from the other half: at random, or `chosen` to reduce the uncertainty of the
  axes. That choice never looks at the votes of the item.
- Metric 1: AUC of agreement over the evaluation pairs inside each item.
- Metric 2: AUC to tell the items that cut across the main axis. It explains less than a quarter of
  the variance of their votes among the evaluation actors, whose votes are never revealed.
- Intervals resample blocks of year and topic.

    .venv/bin/python -m scripts.early_votes un & .venv/bin/python -m scripts.early_votes ep
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from scripts.text_axis import NEAR, RANK, SETUP, folder, pair_auc, prepare, tuned

STEPS = (0, 2, 5, 10, 20, 40)
DRAWS = 5
EVALUATED = 150
CROSS = 0.25


def positive(m):
    values, vectors = np.linalg.eigh((m + m.T) / 2)
    return (vectors * np.maximum(values, 1e-6)) @ vectors.T


def posterior(x, votes, prior, noise):
    """Mean and covariance of the axis weights after some votes. The intercept has a wide prior."""
    x = np.c_[np.ones(len(x)), x]
    wide = np.zeros((x.shape[1], x.shape[1]))
    wide[0, 0], wide[1:, 1:] = 1, prior
    k = x @ wide @ x.T + noise * np.eye(len(x))
    gain = np.linalg.solve(k, x @ wide).T
    return (gain @ votes)[1:], (wide - gain @ x @ wide)[1:, 1:]


def informative(x, prior, noise, size):
    """Greedy choice of the actors that most reduce the uncertainty. It ignores the votes."""
    x = np.c_[np.ones(len(x)), x]
    cov = np.zeros((x.shape[1], x.shape[1]))
    cov[0, 0], cov[1:, 1:] = 1, prior
    out = []
    for _ in range(size):
        cx = x @ cov
        gain = (cx[:, 1:] ** 2).sum(axis=1) / ((cx * x).sum(axis=1) + noise)
        gain[out] = -1
        best = int(np.argmax(gain))
        out.append(best)
        cov = cov - np.outer(cx[best], cx[best]) / (cx[best] @ x[best] + noise)
    return np.array(out)


def year_curves(job):
    from sklearn.feature_extraction.text import TfidfVectorizer

    name, year = job
    items, votes = prepare(name)
    e5 = np.load(folder() / f"{name}-e5.npy")
    old = np.flatnonzero(items.year.between(year - SETUP[name][1], year - 1))
    new = np.flatnonzero(items.year == year)
    if len(old) < 40 or not len(new):
        return []
    votes = votes[:, (votes[old] != 0).mean(axis=0) >= 0.3]
    words = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(items.text.iloc[old])
    words = words.transform(items.text)
    near = (words[new] @ words[old].T).max(axis=1).toarray().ravel()
    past = votes[old]
    there = past != 0
    z = np.where(
        there, past - past.sum(axis=1, keepdims=True) / there.sum(axis=1, keepdims=True), 0
    )
    unit = z / np.linalg.norm(z, axis=1, keepdims=True)
    basis = np.linalg.svd(unit, full_matrices=False)[2][:RANK].T
    b = z @ basis
    noise = ((z - b @ basis.T)[there] ** 2).mean()
    outer = (b[:, :, None] * b[:, None, :]).reshape(len(b), -1)
    from_text = tuned(e5[old], outer)
    rng = np.random.default_rng([7, year])
    rows = []
    for t in new[near < NEAR]:
        v = votes[t]
        priors = {
            "global": positive(outer.mean(axis=0).reshape(RANK, RANK)),
            "text": positive(from_text(e5[t][None])[0].reshape(RANK, RANK)),
        }
        present = np.flatnonzero(v)
        for draw in range(DRAWS):
            order = rng.permutation(present)
            seen, held = order[: len(order) // 2], order[len(order) // 2 :][:EVALUATED]
            if min((v[held] > 0).sum(), (v[held] < 0).sum()) < 3:
                continue
            y = v[held] - v[held].mean()
            main = basis[held, 0] - basis[held, 0].mean()
            share = (y @ main) ** 2 / (y @ y) / (main @ main)
            for how in ("random", "chosen"):
                pick = seen[informative(basis[seen], priors["global"], noise, min(40, len(seen)))]
                pick = pick if how == "chosen" else seen
                for prior, m in priors.items():
                    for k in STEPS:
                        if k > len(seen):
                            continue
                        some = pick[:k]
                        mu, cov = posterior(basis[some], v[some], m, noise) if k else (0, m)
                        w = np.outer(mu, mu) + cov if k else m
                        rows.append(
                            {"item": items.index[t], "year": year, "issue": items.topic.iloc[t]}
                            | {"draw": draw, "how": how, "prior": prior, "votes": k}
                            | {"auc": pair_auc(v[held], basis[held] @ w @ basis[held].T)}
                            | {"share": share, "expected": w[0, 0] / np.trace(w)}
                        )
    return rows


def crossing(d):
    """AUC to separate the items that cut across the main axis, averaged over draws."""
    from scipy.stats import rankdata

    out = []
    for _, g in d.groupby("draw"):
        low = (g.share < CROSS).to_numpy()
        if 5 <= low.sum() <= len(g) - 5:
            r = rankdata(-g.expected)
            n, m = low.sum(), (~low).sum()
            out.append((r[low].sum() - n * (n + 1) / 2) / (n * m))
    return np.mean(out) if out else np.nan


def main(name):
    began = time.time()
    with ProcessPoolExecutor(4) as pool:
        d = pd.DataFrame(
            [r for p in pool.map(year_curves, [(name, y) for y in SETUP[name][0]]) for r in p]
        )
    d.to_parquet(folder() / f"{name}-early.parquet")
    d["block"] = d.year.astype(str) + d.issue.astype(str)
    start = d[(d.votes == 0) & (d.prior == "global")].set_index(["item", "draw", "how"]).auc
    d["gain"] = (
        d.auc - start.reindex(pd.MultiIndex.from_frame(d[["item", "draw", "how"]])).to_numpy()
    )
    rng = np.random.default_rng(0)
    rows = []
    for (how, prior, k), g in d.groupby(["how", "prior", "votes"]):
        by = g.groupby("block").gain.agg(["sum", "size"]).to_numpy()
        w = rng.multinomial(len(by), np.full(len(by), 1 / len(by)), 2000)
        low, high = np.quantile((w @ by[:, 0]) / (w @ by[:, 1]), [0.025, 0.975])
        rows.append(
            {"dataset": name, "how": how, "prior": prior, "votes": k, "items": g["item"].nunique()}
            | {"auc": g.auc.mean(), "gain": g.gain.mean(), "low": low, "high": high}
            | {"cross_auc": crossing(g), "cross_share": (g.share < CROSS).mean()}
        )
    table = pd.DataFrame(rows)
    table.to_csv(folder() / f"{name}-early.csv", index=False, float_format="%.4f")
    print(
        f"\n{name}: {time.time() - began:.0f} s\n{table.round(3).to_string(index=False)}",
        flush=True,
    )


if __name__ == "__main__":
    main(sys.argv[1])

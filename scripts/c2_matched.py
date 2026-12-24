"""Paired forecasts for previously unseen Chilean dyads."""

import numpy as np
import pandas as pd

from scripts.c2_pairs import classify, public
from scripts.chile_v5 import TOPICS, fit


def forecasts(raw, votes):
    test = votes[(votes.year == 2022) & votes.layer.isin(TOPICS)]
    test = test[classify(test, raw, 2014, 2022) == "new"].copy()
    for year, col in [(2014, "old"), (2018, "recent")]:
        z = fit(votes[(votes.year == year) & (votes.layer == "train")]).z
        test[col] = test.i.map(z) * test.j.map(z)
    return test


def balanced(y, x, weights):
    result = 0
    for s in (-1, 1):
        m = y == s
        if not m.any():
            raise ValueError("Both signs required")
        w = weights[:, m]
        with np.errstate(invalid="ignore"):
            result += (w @ x[m]) / w.sum(axis=1) / 2
    return result


def summarize(test):
    common = test.dropna(subset=["old", "recent"])
    ids = np.union1d(common.i, common.j)
    weights = np.vstack(
        [
            np.ones(len(ids)),
            1 - np.eye(len(ids)),
            np.random.default_rng(429).exponential(size=(9999, len(ids))),
        ]
    )
    rows = []
    changes = []

    def stats(d):
        lo, hi = np.quantile(d[len(ids) + 1 :], [0.025, 0.975])
        omit = d[1 : len(ids) + 1]
        return {
            "delta": d[0],
            "low": lo,
            "high": hi,
            "omit_min": np.nanmin(omit),
            "omit_max": np.nanmax(omit),
        }

    for topic in TOPICS:
        t = test[test.layer == topic]
        c = common[common.layer == topic]
        i, j = [np.searchsorted(ids, c[k]) for k in ("i", "j")]
        w = weights[:, i] * weights[:, j]
        y = c.sign.to_numpy()
        a, b = [(c[k].to_numpy() == y).astype(int) for k in ("old", "recent")]
        delta = balanced(y, b - a, w)
        changes.append(delta)
        rows.append(
            dict(
                topic=topic,
                total=len(t),
                old_n=t.old.count(),
                recent_n=t.recent.count(),
                common=len(c),
                actors=len(np.union1d(i, j)),
                positive=sum(y == 1),
                corrected=sum(b > a),
                lost=sum(a > b),
                old=balanced(y, a, w[:1])[0],
                recent=balanced(y, b, w[:1])[0],
                **stats(delta),
            )
        )
    rows.append(dict(topic="security_minus_pensions", **stats(changes[1] - changes[0])))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    data = public("../signed-cleavage-chile/data/mart/signed_network.parquet")
    print(summarize(forecasts(*data)).to_csv(index=False, float_format="%.6f"), end="")

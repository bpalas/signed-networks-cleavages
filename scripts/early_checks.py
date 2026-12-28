"""Two checks of early_votes, added after its result.

`divided` repeats the detection of cross-cutting items without near-unanimous votes. `groups` gives
the same revealed votes to a model that only knows the political group of each member (EP).

    .venv/bin/python -m scripts.early_checks
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from scripts import early_votes as early
from scripts.text_axis import NEAR, RANK, SETUP, folder, pair_auc, prepare


def divided(name):
    items, votes = prepare(name)
    up, down = (votes > 0).sum(axis=1), (votes < 0).sum(axis=1)
    minority = pd.Series(np.minimum(up, down) / (up + down), index=items.index)
    d = pd.read_parquet(folder() / f"{name}-early.parquet")
    d = d[d.prior == "global"].assign(minority=lambda x: x["item"].map(minority))
    rows = []
    for least in (0.05, 0.2, 0.3):
        for (how, k), g in d[d.minority >= least].groupby(["how", "votes"]):
            row = {"dataset": name, "least_minority": least, "how": how, "votes": k}
            row |= {"items": g["item"].nunique(), "cross_share": (g.share < early.CROSS).mean()}
            rows.append(row | {"cross_auc": early.crossing(g)})
    return pd.DataFrame(rows)


def groups(year):
    from scripts.panel_sources import eu_path

    items, votes = prepare("ep")
    member = pd.read_parquet(folder() / "ep-votes.parquet").columns.astype(int)
    m = pd.read_csv(eu_path("group_memberships"))
    m = m[m.start_date < f"{year}-01-01"].sort_values("start_date")
    m = m.drop_duplicates("member_id", keep="last").set_index("member_id")
    group = pd.Series(member).map(m.group_code).fillna("unknown").to_numpy()
    old = np.flatnonzero(items.year.between(year - SETUP["ep"][1], year - 1))
    new = np.flatnonzero(items.year == year)
    panel = (votes[old] != 0).mean(axis=0) >= 0.3
    votes, group = votes[:, panel], group[panel]
    words = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True).fit(items.text.iloc[old])
    words = words.transform(items.text)
    near = (words[new] @ words[old].T).max(axis=1).toarray().ravel()
    past = votes[old]
    there = past != 0
    mean = past.sum(axis=1, keepdims=True) / there.sum(axis=1, keepdims=True)
    z = np.where(there, past - mean, 0)
    unit = z / np.linalg.norm(z, axis=1, keepdims=True)
    code = pd.factorize(group)[0]
    one = np.eye(code.max() + 1)[code]
    bases = {
        "axes": np.linalg.svd(unit, full_matrices=False)[2][:RANK].T,
        "group": one / np.linalg.norm(one, axis=0),
    }
    models = {}
    for name, b in bases.items():
        p = z @ b
        noise = ((z - p @ b.T)[there] ** 2).mean()
        models[name] = b, early.positive(p.T @ p / len(p)), noise
    rng = np.random.default_rng([9, year])
    rows = []
    for t in new[near < NEAR]:
        v = votes[t]
        for draw in range(3):
            order = rng.permutation(np.flatnonzero(v))
            seen, held = order[: len(order) // 2], order[len(order) // 2 :][: early.EVALUATED]
            if min((v[held] > 0).sum(), (v[held] < 0).sum()) < 3:
                continue
            for k in early.STEPS:
                row = {"block": f"{year}{items.topic.iloc[t]}", "votes": k}
                for name, (b, m, noise) in models.items():
                    some = seen[:k]
                    mu, cov = early.posterior(b[some], v[some], m, noise) if k else (0, m)
                    w = np.outer(mu, mu) + cov if k else m
                    row[name] = pair_auc(v[held], b[held] @ w @ b[held].T)
                rows.append(row | {"unknown": (group == "unknown").mean()})
    return pd.DataFrame(rows)


def main():
    with ProcessPoolExecutor(4) as pool:
        parts = list(pool.map(divided, SETUP))
        d = pd.concat(pool.map(groups, SETUP["ep"][0]))
    table = pd.concat(parts)
    table.to_csv(folder() / "early-divided.csv", index=False, float_format="%.4f")
    print(table[table.votes.isin([5, 10])].round(3).to_string(index=False))
    d["gain"] = d["axes"] - d["group"]
    rng = np.random.default_rng(0)
    rows = []
    for k, g in d.groupby("votes"):
        by = g.groupby("block").gain.agg(["sum", "size"]).to_numpy()
        w = rng.multinomial(len(by), np.full(len(by), 1 / len(by)), 2000)
        low, high = np.quantile((w @ by[:, 0]) / (w @ by[:, 1]), [0.025, 0.975])
        means = g[["axes", "group", "gain", "unknown"]].mean().to_dict()
        rows.append({"votes": k} | means | {"low": low, "high": high})
    table = pd.DataFrame(rows)
    table.to_csv(folder() / "early-groups.csv", index=False, float_format="%.4f")
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()

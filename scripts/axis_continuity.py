"""Exploratory two-window transfer. Export aggregates only."""

import argparse
from itertools import pairwise

import numpy as np
import pandas as pd

from scripts import birdwatch_transfer as bw
from scripts import chile_v5 as chile
from scripts import industry_persistence as ff
from scripts.un_transfer import axis, side


def partition(graph, ids):
    z = pd.Series(side(axis(graph)), index=ids)
    return z[z != 0]


def edges(a, ids):
    i, j = np.triu_indices(len(ids), 1)
    valid = a[i, j] != 0
    return pd.DataFrame({"i": ids[i[valid]], "j": ids[j[valid]], "sign": np.sign(a[i, j][valid])})


def compare(first, second, *, draws=199, seed=42):
    """Keep the same actors and held edges for both predictors within each test."""
    a, b = first[0], second[0]
    ids = a.index.intersection(b.index)
    z = np.stack([a.loc[ids], b.loc[ids]])
    n = len(ids)
    base = {
        "n": n,
        "left": len(a),
        "right": len(b),
        "agreement": 0.5 + abs(np.mean(z[0] * z[1])) / 2 if n else np.nan,
    }
    rng = np.random.default_rng(seed)
    idx = np.stack([rng.permutation(n) for _ in range(draws)])
    for layer, before in first[1].items():
        row = dict(base, layer=layer)
        for t, sample in enumerate([before, second[1][layer]]):
            i, j = ids.get_indexer(sample.i), ids.get_indexer(sample.j)
            ok = (i >= 0) & (j >= 0) & (i != j)
            y = sample.sign.to_numpy()[ok]
            row[f"pos{t}"], row[f"neg{t}"] = (y == 1).sum(), (y == -1).sum()
            i, j = i[ok], j[ok]
            scores = chile.score(z, i, j, y)
            row[f"local{t}"], row[f"cross{t}"] = scores[t], scores[1 - t]
            p = np.nan
            if np.isfinite(scores[t]):
                null = chile.score(z[t][idx], i, j, y)
                p = (1 + (null >= scores[t] - 1e-12).sum()) / (draws + 1)
            row[f"p{t}"] = p
        row["gain"] = (row["local0"] + row["local1"] - row["cross0"] - row["cross1"]) / 2
        yield row


def balanced(pred, y):
    if not ((y == 1).any() and (y == -1).any()):
        return np.nan
    return (pred[y == 1].mean() + 1 - pred[y == -1].mean()) / 2


def checked_panel(raw):
    """Enforce the headline pilot split before any sign aggregation."""
    if raw.article_id.isna().any() or raw[["year", "layer", "i", "j"]].isna().any().any():
        raise ValueError("Incomplete Chile identifiers")
    units = raw[["article_id", "year", "layer"]].drop_duplicates()
    if units.article_id.duplicated().any():
        raise ValueError("Article shared across windows or layers")
    if set(units.year) != {2014, 2018, 2022}:
        raise ValueError("Expected three adjacent Chile windows")
    raw = raw.copy()
    raw[["i", "j"]] = np.sort(raw[["i", "j"]].to_numpy(), axis=1)
    return raw


def forward(raw):
    raw = checked_panel(raw)
    data = chile.aggregate(raw)
    for a, b in pairwise([2014, 2018, 2022]):
        train = data[(data.year == a) & (data.layer == "train")]
        panel = chile.fit(train)
        z = panel.z
        draws = chile.permute(
            np.random.default_rng(8900 + a), z.to_numpy(), panel.strata.to_numpy()
        )
        rows = []
        means = (
            pd.concat([train.groupby(k).sign.agg(["sum", "count"]) for k in ["i", "j"]])
            .groupby(level=0)
            .sum()
        )
        bias = means["sum"] / means["count"]
        seen = raw.loc[(raw.year == a) & (raw.layer == "train"), ["i", "j"]].drop_duplicates()
        for k in chile.TOPICS:
            test = data[(data.year == b) & (data.layer == k)].merge(
                seen, how="left", indicator=True
            )
            for status in ["both", "left_only"]:
                subset = test[test._merge == status]
                ok = subset.i.isin(z.index) & subset.j.isin(z.index)
                frame = subset[ok]
                i, j, y = frame.i, frame.j, frame.sign
                pred = (i.map(z) == j.map(z)).astype(float)
                ref = (1 + np.sign(i.map(bias) + j.map(bias))) / 2
                obs = balanced(pred, y)
                null = chile.score(
                    draws, z.index.get_indexer(i), z.index.get_indexer(j), y.to_numpy()
                )
                p = (
                    (1 + (null >= obs - 1e-12).sum()) / (len(null) + 1)
                    if np.isfinite(obs)
                    else np.nan
                )
                rows.append(
                    {
                        "p": p,
                        "start": a,
                        "end": b,
                        "layer": k,
                        "repeated": status == "both",
                        "total": len(subset),
                        "positive": (y == 1).sum(),
                        "negative": (y == -1).sum(),
                        "axis": obs,
                        "frequency": balanced(ref, y),
                    }
                )
        yield from rows


def empirical():
    data = chile.aggregate(checked_panel(chile.load()))
    windows = {}
    for year, frame in data.groupby("year"):
        windows[year] = (
            chile.fit(frame[frame.layer == "train"]).z,
            {k: frame[frame.layer == k] for k in chile.TOPICS},
        )
    yield "Chile", windows
    quarters = {}
    for q, frame in enumerate(bw.split(bw.source(), True), 1):
        held = bw.LAYERS[0]
        train = frame[frame.layer != held]
        counts = train.groupby("participantId").size()
        ids = counts[counts >= 5].index.to_numpy()

        def graph(data, ids=ids):
            x = np.nan_to_num(bw.table(data, ids))
            a = x @ x.T
            np.fill_diagonal(a, 0)
            return a

        quarters[q] = (
            partition(graph(train), ids),
            {held: edges(graph(frame[frame.layer == held]), ids)},
        )
    yield "Birdwatch", quarters
    value, equal = ff.source()
    for residual, parity in [(False, 0), (True, 0), (True, 1)]:
        windows = {}
        for year in ff.YEARS:
            dates = value.index
            within = (dates.year >= year) & (dates.year < year + 5)
            a = ff.network(value.loc[within & (dates.month % 2 == parity)].to_numpy(), residual)
            b = ff.network(equal.loc[within & (dates.month % 2 != parity)].to_numpy(), residual)
            ids = value.columns.to_numpy()
            windows[year] = (partition(a, ids), {"equal": edges(b, ids)})
        yield ("FF49_swapped" if parity else "FF49_residual" if residual else "FF49_raw"), windows


def simulate(seed, case):
    rng = np.random.default_rng(seed)
    ids = np.arange(160)
    groups = rng.permutation(ids % 4)
    x, y = np.where(groups < 2, 1, -1), np.where(groups % 2, 1, -1)
    u, v = np.triu_indices(len(ids), 1)
    windows = {}
    for t in (0, 1):
        parts = {}
        for k, sample in zip("ABC", rng.choice(len(u), (3, 1200), replace=False), strict=True):
            i, j = u[sample], v[sample]
            change = t and (case == "realignment" or (case == "fragmentation" and k == "C"))
            z = y if change else x
            noise = case in ("noise", "emergence" if t == 0 else "loss")
            s = z[i] * z[j] * np.where(rng.random(len(i)) < (0.5 if noise else 0.15), -1, 1)
            if k == "A":
                a = np.zeros((len(ids), len(ids)))
                a[i, j] = a[j, i] = s
                fitted = partition(a, ids)
            else:
                parts[k] = pd.DataFrame({"i": i, "j": j, "sign": s})
        windows[t] = fitted, parts
    return windows


def run(mode, seeds):
    if mode == "pairs":
        rows = list(forward(chile.load()))
        adjusted = chile.holm([r["p"] if np.isfinite(r["p"]) else 1 for r in rows])
        for row, p in zip(rows, adjusted, strict=True):
            yield {**row, "holm": p if np.isfinite(row["p"]) else np.nan}
        return
    if mode == "synthetic":
        cases = ["stable", "noise", "emergence", "loss", "realignment", "fragmentation"]
        panels = ((c, s, simulate(s, c)) for s in range(seeds) for c in cases)
    else:
        panels = ((c, 0, w) for c, w in empirical())
    for name, seed, windows in panels:
        for a, b in pairwise(windows):
            for row in compare(windows[a], windows[b], seed=seed + 42):
                yield dict(network=name, seed=seed, start=a, end=b, **row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["synthetic", "empirical", "pairs"])
    parser.add_argument("--seeds", type=int, default=50)
    args = parser.parse_args()
    print(pd.DataFrame(run(args.mode, args.seeds)).to_csv(index=False, float_format="%.6f"), end="")

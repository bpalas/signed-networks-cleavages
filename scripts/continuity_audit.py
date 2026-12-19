"""Distinguish latent-axis movement from changes in the sign partition."""

import re
from itertools import pairwise, product

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from scripts.margin_transfer import path
from scripts.un_transfer import axis, blocks, fit, holm, projector, sensitivities, side
from scripts.vote_replication import project, united_nations

YEARS = range(1995, 2020, 5)


def similarity(x, y):
    if np.std(x) < 1e-12 or np.std(y) < 1e-12:
        return np.nan
    return abs(np.corrcoef(x, y)[0, 1])


def direction(q):
    values, vectors = np.linalg.eigh(q)
    gap = values[-1] - values[-2]
    if gap < 1e-10:
        raise ValueError("Undefined consensus")
    return vectors[:, -1], gap


def title_key(title, event):
    if pd.isna(title):
        return f"missing {event}"
    title = re.split(r"\s*:\s*resolution\b", title.casefold())[0]
    return " ".join(re.findall(r"\w+", title))


def matrix(table, metadata, balanced):
    keys = metadata.loc[table.columns, "family"]
    weights = 1 / keys.map(keys.value_counts()).to_numpy(float) if balanced else np.ones(len(keys))
    votes = table.to_numpy(float)
    active = np.isfinite(votes).any(axis=0)
    x = project(votes[:, active])
    net = x.T @ (x * weights[active, None])
    np.fill_diagonal(net, 0)
    return net


def fixed_panel():
    data = united_nations(1990, 2019, whole=True)
    meta = data.drop_duplicates("event").set_index("event")
    meta["family"] = [title_key(s, i) for i, s in meta.short.items()]
    tables = blocks(data)
    sources = sorted(set(data.topic) - {"hr"})
    panels = [fit(tables, t, sources)[0] for t in YEARS]
    actors = sorted(set.intersection(*map(set, panels)))
    return tables, meta, sources, actors


def heldout():
    tables, meta, sources, actors = fixed_panel()
    rows = []
    for year in YEARS:
        x = [tables[year, j].reindex(actors) for j in sources]
        pred = np.stack(
            [
                side(direction(np.mean([projector(matrix(a, meta, b)) for a in x], axis=0))[0])
                for b in (False, True)
            ]
        )
        test = tables[year, "hr"].reindex(actors)
        v = test.to_numpy(float)
        _, _, valid = sensitivities(pred, v)
        events = test.columns[valid]
        keys = meta.loc[events, "family"]
        weights = np.stack([np.ones(len(keys)), 1 / keys.map(keys.value_counts()).to_numpy(float)])
        draws, idx = path(pred, v[:, valid], 97000 + year, weights=weights)
        for k in (0, 1):
            score = draws[idx, k]
            rows.append(
                {
                    "year": year,
                    "titles": bool(k),
                    "events": len(keys),
                    "groups": keys.nunique(),
                    "missing": meta.loc[events, "short"].isna().sum(),
                    "score": score,
                    "reference": draws[:, k].mean(),
                    "excess": score - draws[:, k].mean(),
                    "p": (draws[:, k] >= score - 1e-12).mean(),
                }
            )
    frame = pd.DataFrame(rows)
    frame["holm"] = holm(frame.p)
    return frame


def audit():
    tables, meta, sources, actors = fixed_panel()
    for balanced in [False, True]:
        series = []
        for t in YEARS:
            x = [tables[t, j].reindex(actors) for j in sources]

            def combine(items, balanced=balanced):
                return direction(
                    np.mean([projector(matrix(item, meta, balanced)) for item in items], axis=0)
                )

            full, gap = combine(x)
            by_year = [
                combine([a.loc[:, meta.loc[a.columns, "year"].to_numpy() != y] for a in x])[0]
                for y in range(t, t + 5)
            ]
            by_topic = [combine(x[:i] + x[i + 1 :])[0] for i in range(len(x))]
            series.append((full, gap, by_year, by_topic))
        central = series[1][0]
        keep = side(central) == np.sign(side(central).sum())
        for year, left, right in zip(list(YEARS)[1:], series[:-1], series[1:], strict=True):
            for metric, convert in [
                ("continuous", lambda x: x),
                ("binary", side),
                ("rank", rankdata),
            ]:

                def sim(a, b, convert=convert):
                    return similarity(convert(a), convert(b))

                yr = [sim(a, b) for a, b in product(left[2], right[2])]
                tp = [sim(a, b) for a, b in zip(left[3], right[3], strict=True)]
                yield {
                    "year": year,
                    "actors": len(actors),
                    "titles": balanced,
                    "metric": metric,
                    "continuity": sim(left[0], right[0]),
                    "without_small_2000": sim(left[0][keep], right[0][keep]),
                    "gap_before": left[1],
                    "gap_after": right[1],
                    "small_before": min((left[0] < 0).sum(), (left[0] > 0).sum()),
                    "small_after": min((right[0] < 0).sum(), (right[0] > 0).sum()),
                    "year_min": np.nanmin(yr),
                    "year_max": np.nanmax(yr),
                    "year_median": np.nanmedian(yr),
                    "year_defined": np.isfinite(yr).sum(),
                    **dict(zip(sources, tp, strict=True)),
                }


def simulate(seed, case):
    rng = np.random.default_rng(seed)
    n = 40
    u, v = np.triu_indices(n, 1)
    support = []
    truth = []
    scores = []
    for t in range(6):
        z = np.repeat([1.0, -1.0], 20)
        moves = (
            2 * t if case == "gradual" else 10 if case in ("break", "weak_break") and t >= 3 else 0
        )
        if case == "reversal" and t in (2, 3):
            moves = 10
        z[:moves] = -1
        z[20 : 20 + moves] = 1
        noise = (
            0.45
            if (case == "weak_end" and t >= 4)
            or (case == "weak" and t == 3)
            or (case in ("weak_twice", "weak_break") and t in (2, 3))
            else 0.35
        )
        g = np.zeros((n, n))
        g[u, v] = z[u] * z[v] * np.where(rng.random((3, len(u))) < noise, -1, 1).sum(axis=0)
        # Each squared sum contains three unit terms and twice the three pair products.
        support.append((np.mean(g[u, v] ** 2) - 3) / 6)
        truth.append(z)
        scores.append(axis(g + g.T))
    return np.array([curve(s) for s in [truth, scores, list(map(side, scores))]]), min(support)


def curve(s):
    adjacent = [similarity(x, y) for x, y in pairwise(s)]
    # Confirm with a second pair that shares neither observation.
    confirmed = [max(adjacent[i], similarity(s[i - 1], s[i + 2])) for i in range(1, len(s) - 2)]
    endpoints = max(similarity(s[0], s[-1]), similarity(s[1], s[-2]))
    return adjacent + confirmed + [endpoints]


def benchmark(reps=300):
    raw = [simulate(i, "stable") for i in range(reps)]
    calibration = np.stack([a for a, _ in raw])
    floor = np.quantile([b for _, b in raw], 0.01, method="lower")

    for case in (
        "stable",
        "gradual",
        "break",
        "weak",
        "weak_twice",
        "weak_break",
        "weak_end",
        "reversal",
    ):
        samples = [simulate(60000 + i, case) for i in range(reps)]
        values = np.stack([a for a, _ in samples])
        reliable = np.array([b for _, b in samples]) >= floor
        for rule, part, location in [
            ("adjacent", slice(0, 5), 2),
            ("confirmed", slice(5, 8), 1),
            ("endpoints", slice(8, 9), None),
        ]:
            threshold = np.quantile(
                calibration[:, :, part].min(axis=2), 0.05, axis=0, method="lower"
            )
            for j, name in enumerate(["continuous", "binary"], 1):
                scores = values[:, j, part]
                flags = scores.min(axis=1) < threshold[j]
                yield {
                    "scenario": case,
                    "rule": rule,
                    "metric": name,
                    "reps": reps,
                    "threshold": threshold[j],
                    "true_min": values[0, 0, part].min(),
                    "median_min": np.median(scores.min(axis=1)),
                    "flag_rate": flags.mean(),
                    "support_floor": floor,
                    "indeterminate": 1 - reliable.mean(),
                    "supported_flag": np.mean(flags & reliable),
                    "mae": np.mean(abs(scores - values[:, 0, part])),
                    "located": np.mean(flags & (scores.argmin(axis=1) == location))
                    if case in ("break", "weak_break") and location is not None
                    else None,
                }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--simulate", action="store_true")
    group.add_argument("--heldout", action="store_true")
    args = parser.parse_args()
    rows = benchmark() if args.simulate else heldout() if args.heldout else audit()
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.6f"), end="")

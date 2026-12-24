"""Check the C2 pilot and calibrate how much change estimation alone induces. Aggregates only.

python -m scripts.c2_calibration checks     partitions, frozen axis, coverage, republished texts
python -m scripts.c2_calibration split      week-block halves within and between windows
python -m scripts.c2_calibration simulate   stable or partly switched axis on the observed pairs
"""

import argparse
import hashlib
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import pairwise, product

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from scipy.optimize import minimize
from scipy.special import expit

from scripts import chile_v5 as chile
from scripts.axis_continuity import balanced, forward
from scripts.un_transfer import axis, side

SHARES = (0, 0.05, 0.1, 0.15, 0.2)


# Checks of the pilot


def article_bodies(ids):
    """Digest of each normalized body, none if empty, and publication date."""
    rows = []
    source = pq.ParquetFile(chile.ROOT / "articles_text_v5.parquet")
    for batch in source.iter_batches(4096, columns=["article_id", "publish_date", "body"]):
        for article, date, body in zip(*[c.to_pylist() for c in batch.columns], strict=True):
            if article in ids:
                text = " ".join((body or "").lower().split())
                digest = (
                    hashlib.blake2b(text.encode(), digest_size=12).hexdigest() if text else None
                )
                rows.append((article, date, digest))
    return pd.DataFrame(rows, columns=["article_id", "date", "body"]).set_index("article_id")


def crossing(data, bodies):
    """Articles whose exact body also appears in another window or layer."""
    cells = data[["article_id", "year", "layer"]].drop_duplicates()
    cells["body"] = cells.article_id.map(bodies.body)
    count = cells.groupby("body")[["year", "layer"]].nunique().max(axis=1)
    return set(cells.article_id[cells.body.isin(count.index[count > 1])])


def separate(data):
    """Raise if an article reaches two windows or layers, or a pair is stored in two orders."""
    if data.groupby("article_id")[["year", "layer"]].nunique().max().max() != 1:
        raise ValueError("An article crosses partitions")
    if not (data.i < data.j).all():
        raise ValueError("Pairs are not stored without order")


def frozen(data):
    """The past axis must be identical when every later or held record is removed."""
    edges = chile.aggregate(data)
    for year in sorted(data.year.unique())[:-1]:
        full = chile.fit(edges[(edges.year == year) & (edges.layer == "train")]).z
        alone = data[(data.year == year) & (data.layer == "train")]
        if not full.equals(chile.fit(chile.aggregate(alone)).z):
            raise ValueError("The past axis depends on later or held records")


def coverage(data):
    """All held pairs by sign, transition, topic and earlier presence, evaluable or not."""
    edges = chile.aggregate(data)
    for a, b in pairwise(sorted(data.year.unique())):
        known = chile.fit(edges[(edges.year == a) & (edges.layer == "train")]).index
        seen = data.loc[(data.year == a) & (data.layer == "train"), ["i", "j"]].drop_duplicates()
        for topic in chile.TOPICS:
            test = edges[(edges.year == b) & (edges.layer == topic)]
            test = test.merge(seen, how="left", indicator=True)
            ok = test.i.isin(known) & test.j.isin(known)
            for repeated, sign in product((True, False), (1, -1)):
                cell = test._merge.eq("both").eq(repeated) & test.sign.eq(sign)
                yield {
                    "start": a,
                    "end": b,
                    "layer": topic,
                    "repeated": repeated,
                    "sign": sign,
                    "total": int(cell.sum()),
                    "evaluable": int((cell & ok).sum()),
                }


# Week-block halves


def overlap(a, b):
    ids = a.index.intersection(b.index)
    return 0.5 + abs((a[ids] * b[ids]).mean()) / 2, ids


def accuracy(z, held, ids):
    """Balanced accuracy on held pairs whose two actors belong to ids."""
    ok = held.i.isin(ids) & held.j.isin(ids)
    i, j, y = held.i[ok], held.j[ok], held.sign[ok]
    return balanced((i.map(z) == j.map(z)).astype(float), y)


def exchange(a, b):
    """Agreement and mean loss when two axes with their own held pairs are swapped."""
    agree, ids = overlap(a[0], b[0])
    row = {"agreement": agree, "actors": len(ids)}
    for topic in chile.TOPICS:
        local = accuracy(a[0], a[1][topic], ids) + accuracy(b[0], b[1][topic], ids)
        cross = accuracy(b[0], a[1][topic], ids) + accuracy(a[0], b[1][topic], ids)
        row[f"gain_{topic}"] = (local - cross) / 2
    return row


def halves(votes, seed):
    """Split whole weeks at random in every window. Compare within and between windows."""
    rng = np.random.default_rng(seed)
    weeks = votes.week.unique()
    half = votes.week.map(dict(zip(weeks, rng.permutation(len(weeks)) % 2, strict=True)))
    fitted = {}
    for (year, h), part in votes.groupby([votes.year, half]):
        total = part.groupby(["layer", "i", "j"]).sign.sum()
        edges = np.sign(total[total != 0]).reset_index()
        fitted[year, h] = (
            chile.fit(edges[edges.layer == "train"]).z,
            {k: edges[edges.layer == k] for k in chile.TOPICS},
        )
    years = sorted(votes.year.unique())
    rows = [
        {"seed": seed, "start": y, "end": y, **exchange(fitted[y, 0], fitted[y, 1])} for y in years
    ]
    for a, b in pairwise(years):
        for g, h in product((0, 1), repeat=2):
            rows.append(
                {"seed": seed, "start": a, "end": b, **exchange(fitted[a, g], fitted[b, h])}
            )
    return rows


def summarize_halves(rows):
    """Disattenuated agreement assumes independent errors in the two halves of a window."""
    frame = pd.DataFrame(rows)
    # Average the four cross-window combinations first. A split is the unit of repetition.
    split = frame.groupby(["start", "end", "seed"]).mean()
    out = split.groupby(["start", "end"]).mean()
    for name in split:
        out[f"{name}_low"] = split[name].groupby(["start", "end"]).quantile(0.025)
        out[f"{name}_high"] = split[name].groupby(["start", "end"]).quantile(0.975)
    r = 2 * out.agreement - 1
    out["expected_if_stable"] = [
        (1 + np.sqrt(r[a, a] * r[b, b])) / 2 if a != b else np.nan for a, b in out.index
    ]
    return out.reset_index()


# Simulations on the observed pairs


def design(first, second):
    """Actor positions and observed pairs of two consecutive windows."""
    windows = [first, second]
    ids = np.unique(np.concatenate([w[["i", "j"]].to_numpy().ravel() for w in windows]))
    cells = []
    for w in windows:
        parts = {}
        for layer in ("train", *chile.TOPICS):
            e = w[w.layer == layer]
            parts[layer] = (ids.searchsorted(e.i), ids.searchsorted(e.j), e.sign.to_numpy(float))
        cells.append(parts)
    return len(ids), cells


def estimate(n, i, j, y):
    """Same estimator as chile_v5.fit on integer positions. Zero marks no forecast."""
    graph = np.zeros((n, n))
    graph[i, j] = graph[j, i] = y
    keep = abs(graph).sum(axis=1) >= 5
    z = np.zeros(n)
    z[keep] = side(axis(graph[np.ix_(keep, keep)]))
    return z


def hits(z, i, j, y, among=None):
    ok = (z[i] != 0) & (z[j] != 0) if among is None else among[i] & among[j]
    return balanced((z[i[ok]] == z[j[ok]]).astype(float), y[ok])


def statistics(n, cells):
    z = [estimate(n, *c["train"]) for c in cells]
    common = (z[0] != 0) & (z[1] != 0)
    row = {"agreement": 0.5 + abs((z[0] * z[1])[common].mean()) / 2}
    for t in (0, 1):
        row[f"train{t}"] = hits(z[t], *cells[t]["train"])
    for k in chile.TOPICS:
        for t in (0, 1):
            row[f"local{t}_{k}"] = hits(z[t], *cells[t][k], common)
            row[f"cross{t}_{k}"] = hits(z[1 - t], *cells[t][k], common)
        row[f"update_{k}"] = row[f"local1_{k}"] - row[f"cross1_{k}"]
        row[f"gain_{k}"] = (row[f"local0_{k}"] - row[f"cross0_{k}"] + row[f"update_{k}"]) / 2
    return row


def propensities(n, i, j, y, x, ridge=1.0):
    """Logistic model with intercept, actor propensities and the planted axis."""

    def loss(w):
        eta = w[0] + w[1] * x + w[2 + i] + w[2 + j]
        r = expit(eta) - (y > 0)
        value = np.logaddexp(0, eta).sum() - eta[y > 0].sum() + ridge * (w[2:] @ w[2:]) / 2
        b = np.bincount(i, r, n) + np.bincount(j, r, n) + ridge * w[2:]
        return value, np.concatenate([[r.sum(), r @ x], b])

    return minimize(loss, np.zeros(n + 2), jac=True, method="L-BFGS-B").x


def plant(n, cells, actors):
    """A single axis from both windows, with cell-specific base rates and signal."""
    graph = np.zeros((n, n))
    for c in cells:
        i, j, y = c["train"]
        np.add.at(graph, (i, j), y)
        np.add.at(graph, (j, i), y)
    z = side(axis(graph))
    z[z == 0] = 1
    base, signal = [], []
    for c in cells:
        i, j, y = c["train"]
        w = propensities(n, i, j, y, z[i] * z[j], 1.0 if actors else 1e6)
        base.append({})
        signal.append({})
        for k, (i, j, y) in c.items():
            shift = w[2 + i] + w[2 + j]
            x = z[i] * z[j]

            def loss(v, x=x, y=y, shift=shift):
                eta = v[0] + v[1] * x + shift
                return np.logaddexp(0, eta).sum() - eta[y > 0].sum()

            a, s = minimize(loss, [0, 0.5], method="BFGS").x
            base[-1][k], signal[-1][k] = a + shift, s
    return z, base, signal


def draw(cells, z, base, signal, rng, share=0.0):
    """Independent signs per pair and window. A share of actors switches side in the second."""
    later = z * np.where(rng.permutation(len(z)) < round(share * len(z)), -1, 1)
    out = []
    for t, c in enumerate(cells):
        truth = z if t == 0 else later
        out.append({})
        for k, (i, j, _) in c.items():
            p = expit(base[t][k] + signal[t][k] * truth[i] * truth[j])
            out[t][k] = i, j, np.where(rng.random(len(i)) < p, 1.0, -1.0)
    return out


def tune(n, cells, planted, observed, rounds=12, reps=24):
    """Scale each signal until simulated in-sample and held accuracy match the observed ones."""
    z, base, signal = planted
    for r in range(rounds):
        sims = pd.DataFrame(
            statistics(n, draw(cells, z, base, signal, np.random.default_rng([7, r, s])))
            for s in range(reps)
        ).mean()
        for t in (0, 1):
            for k in signal[t]:
                name = f"train{t}" if k == "train" else f"local{t}_{k}"
                ratio = (observed[name] - 0.5) / max(sims[name] - 0.5, 0.01)
                signal[t][k] *= np.clip(ratio, 0.5, 2)
    return z, base, signal


def replicate(task, setups):
    key, share, seed = task
    n, cells, planted = setups[key]
    rng = np.random.default_rng([seed, round(100 * share), key[0], key[1]])
    row = statistics(n, draw(cells, *planted, rng, share))
    return {"start": key[0], "actors": bool(key[1]), "share": share, "seed": seed, **row}


def simulate(data, reps, pool):
    edges = chile.aggregate(data)
    years = sorted(edges.year.unique())
    observed, jobs = {}, {}
    for a, b in pairwise(years):
        n, cells = design(edges[edges.year == a], edges[edges.year == b])
        observed[a] = statistics(n, cells)
        for actors in (0, 1):
            planted = plant(n, cells, actors)
            job = pool.submit(tune, n, cells, planted, observed[a])
            jobs[int(a), actors] = n, cells, job
    setups = {k: (n, c, job.result()) for k, (n, c, job) in jobs.items()}
    tasks = list(product(setups, SHARES, range(reps)))
    sims = pd.DataFrame(pool.map(partial(replicate, setups=setups), tasks, chunksize=25))
    for (start, actors, share), g in sims.groupby(["start", "actors", "share"]):
        for name in g.columns[4:]:
            v, obs = g[name], observed[start][name]
            tail = (v <= obs) if name == "agreement" else (v >= obs)
            yield {
                "start": start,
                "actor_effects": actors,
                "switched": share,
                "statistic": name,
                "observed": obs,
                "mean": v.mean(),
                "low": v.quantile(0.025),
                "high": v.quantile(0.975),
                "p": (1 + tail.sum()) / (len(v) + 1),
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["checks", "split", "simulate"])
    parser.add_argument("--reps", type=int, default=400)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    data = chile.load()
    if args.mode == "simulate":
        with ProcessPoolExecutor(args.workers) as pool:
            out = pd.DataFrame(simulate(data, args.reps, pool))
    else:
        bodies = article_bodies(set(data.article_id))
        if args.mode == "checks":
            separate(data)
            frozen(data)
            repeated = crossing(data, bodies)
            rows = []
            for sample, part in (
                ("full", data),
                ("without_republished", data[~data.article_id.isin(repeated)]),
            ):
                cover = pd.DataFrame(coverage(part))
                keys = ["start", "end", "layer", "repeated"]
                cover = cover.pivot(index=keys, columns="sign", values=["total", "evaluable"])
                cover.columns = [f"{n}_{'pos' if s > 0 else 'neg'}" for n, s in cover.columns]
                scores = pd.DataFrame(forward(part))[keys + ["axis", "frequency", "p"]]
                rows.append(
                    scores.merge(cover.reset_index(), on=keys).assign(
                        sample=sample, articles=part.article_id.nunique()
                    )
                )
            out = pd.concat(rows)
        else:
            by = ["year", "layer", "i", "j", "article_id"]
            votes = np.sign(data.groupby(by).sign.sum()).reset_index()
            dates = pd.to_datetime(votes.article_id.map(bodies.date))
            votes["week"] = dates.dt.to_period("W").astype(str)
            with ProcessPoolExecutor(args.workers) as pool:
                rows = pool.map(partial(halves, votes), range(args.reps), chunksize=5)
                out = summarize_halves([r for part in rows for r in part])
    print(out.to_csv(index=False, float_format="%.6f"), end="")


if __name__ == "__main__":
    main()

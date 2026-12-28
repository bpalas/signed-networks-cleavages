"""How far does the memory of a cleavage reach? Local and global forecasts by common neighbours.

Rules in docs/research/experiments/09-reach/protocol.md, written before any score. Training votes are
hidden at random to create pairs that never met and share no neighbour. The topic of the test is
always left out of the training. Every predictor uses the same matrix and differs only in how far
it looks: the actor, two steps, three steps or the whole network.

    python -m scripts.reach un ep movielens chile
    python -m scripts.reach derstandard
"""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy.stats import t as student
from signed_roles.paths import DATA_INTERIM, DATA_RAW, ROOT

from scripts import layer_bench as bench

OUT = ROOT / "docs/research/experiments/09-reach"
CHILE_RAW = DATA_RAW / "red-v5-chile"
LEVELS = (0.5, 1, 2, 5, 15)  # mean common neighbours of a pair
BINS = {"0": (0, 0), "1-2": (1, 2), "3-9": (3, 9), "10+": (10, 10**6)}
MODELS = ["tendency", "two", "three", "axis", "rank3"]
MODELS += ["tendency_signs", "two_signs", "three_signs", "axis_signs"]
CAP = 4_000  # evaluated pairs per bin and cell
SAVE = 500  # of them, kept in the private folder to fit combined models
REPS = 200
DRAWS = {"un": 8, "ep": 4, "movielens": 3, "derstandard": 2}


# ---------------------------------------------------------------- predictors


def degrees(count):
    return (count > 0).sum(axis=0)


def common_mean(count):
    """Mean number of common neighbours over all pairs, from the degrees alone."""
    d, n = degrees(count).astype(float), len(count)
    return (d * (d - 1)).sum() / (n * (n - 1))


def steps(s):
    """Paths of two and three steps, normalised by the strength of both ends."""
    root = np.sqrt(np.maximum(np.abs(s).sum(axis=0), 1e-9))
    p = s / root / root[:, None]
    two = p @ p
    return two, two @ p


def centred(signed, count):
    """Co-votes without the mean agreement, so that consensus is no signal."""
    return signed - signed.sum() / count.sum() * count


def scores(s, count):
    """Pair scores from centred relations. `count` is the evidence behind each of them."""
    signs = np.sign(s)
    rate = s.sum(axis=0) / np.maximum(count.sum(axis=0), 1)
    rate_signs = signs.sum(axis=0) / np.maximum(degrees(count), 1)
    two, three = steps(s)
    two_signs, three_signs = steps(signs)
    return {
        "tendency": rate[:, None] + rate,
        "two": two,
        "three": three,
        "axis": bench.spectral(s),
        "rank3": bench.spectral(s, 3),
        "tendency_signs": rate_signs[:, None] + rate_signs,
        "two_signs": two_signs,
        "three_signs": three_signs,
        "axis_signs": bench.spectral(signs),
    }


def actor_terms(tendency):
    """What two individual tendencies say together beyond their sum. No division is involved."""
    rate = np.diag(tendency) / 2
    return {"gap": np.abs(rate[:, None] - rate), "product": rate[:, None] * rate}


# ---------------------------------------------------------------- hidden votes


def covotes(votes, panel, keep=slice(None)):
    x = bench.table(votes.take(keep), panel)
    return bench.gram(x), bench.gram(abs(x))


def share_kept(votes, panel, u, target):
    """Probability of keeping a vote that reaches a mean number of common neighbours."""
    low, high = -16.0, 0.0
    if common_mean(covotes(votes, panel)[1]) <= target:
        return 1.0
    for _ in range(11):
        middle = (low + high) / 2
        many = common_mean(covotes(votes, panel, u < np.exp(middle))[1]) > target
        low, high = (low, middle) if many else (middle, high)
    return float(np.exp((low + high) / 2))


# ---------------------------------------------------------------- evaluation


def weights(actors):
    """Bootstrap weights that depend only on the actor, equal in every cell and process."""
    return np.stack([np.random.default_rng([13, a]).exponential(size=REPS) for a in actors], axis=1)


def balance(agree, conflict):
    """Weight of a cell: its harmonic number of cases."""
    return agree * conflict / (agree + conflict)


def resample(sign, value, w):
    """AUC and weight of a cell in every resample. A few actors can hold most of the conflict."""
    return np.stack([bench.auc(sign, value, w), balance(w @ (sign > 0), w @ (sign < 0))])


def pooled(draws):
    """Mean over cells in every resample, from an array of cells by (AUC, weight) by resample."""
    draws = np.asarray(draws)
    return (draws[:, 0] * draws[:, 1]).sum(axis=0) / draws[:, 1].sum(axis=0)


def evaluate(scores, met, common, active, y, noise, rng, extra=None, cap=CAP, save=SAVE):
    """AUC of every predictor in each bin of common neighbours, among pairs that never met."""
    i, j = np.triu_indices(len(y), 1)
    ok = (y[i, j] != 0) & ~met[i, j] & active[i] & active[j]
    i, j = i[ok], j[ok]
    rows, boot, kept = [], [], []
    if extra is not None:
        extra = scores | actor_terms(scores["tendency"]) | extra
    for name, (low, high) in BINS.items():
        at = np.flatnonzero((common[i, j] >= low) & (common[i, j] <= high))
        if len(at) > cap:
            at = rng.choice(at, cap, replace=False)
        a, b = i[at], j[at]
        sign = y[a, b]
        p, q = int((sign > 0).sum()), int((sign < 0).sum())
        if min(p, q) < 10:
            continue
        w = noise[:, a] * noise[:, b]
        for model, s in scores.items():
            rows.append((name, model, p, q, bench.auc(sign, s[a, b])))
            boot.append(resample(sign, s[a, b], w))
        if extra is not None:
            data = {"bin": name, "y": sign, "i": a, "j": b}
            data |= {m: s[a, b] for m, s in extra.items()}
            # Its own generator, so that what is saved never changes what is evaluated.
            some = np.random.default_rng(0).permutation(len(a))[:save]
            kept.append(pd.DataFrame(data).iloc[some])
    return rows, boot, kept


def by_blocks(s, count, group):
    """Mean centred agreement between the groups of both actors, learnt from the same relations."""
    code = pd.factorize(group)[0]
    one = np.eye(code.max() + 1, dtype=np.float32)[code]
    return (one.T @ s @ one / (one.T @ count @ one + 5))[code][:, code]


def transition(job, scorer=scores):
    """Every topic, level and draw of one pair of consecutive windows."""
    name, number = job
    (window, now), (_, after) = pair_of_windows(name, number)
    rng = np.random.default_rng([31, number])
    panel, _ = bench.frame(now)
    noise = weights(panel)
    group = groups(panel, window) if name == "ep" else None
    rows, boot, kept = [], [], []
    for topic, test in after.items():
        rest = [v for k, v in now.items() if k != topic]
        if not rest:
            continue
        train = bench.concat(rest)
        train = train.take(np.isin(train.actor, panel))
        y = np.sign(covotes(test, panel)[0])
        if min((y > 0).sum(), (y < 0).sum()) < 20:
            continue
        cut = {}
        for draw in range(DRAWS[name]):
            u = rng.random(len(train))
            for level in LEVELS:
                if level not in cut:
                    cut[level] = share_kept(train, panel, u, level)
                signed, count = covotes(train, panel, u < cut[level])
                linked, s = (count > 0).astype(np.float32), centred(signed, count)
                same = None
                if group is not None:
                    same = {"same": (group[:, None] == group).astype(float)}
                    same["block"] = by_blocks(s, count, group)
                out = evaluate(
                    scorer(s, count), count > 0, linked @ linked, degrees(count) > 0,
                    y, noise, rng, same,
                )  # fmt: skip
                key = (window, topic, draw, level)
                rows += [key + r for r in out[0]]
                boot += out[1]
                kept += [
                    k.assign(window=number, topic=topic, draw=draw, level=level) for k in out[2]
                ]
    for k in kept:
        k["i"], k["j"] = panel[k.i], panel[k.j]
    return rows, boot, pd.concat(kept) if kept else None


# ---------------------------------------------------------------- sources


def pair_of_windows(name, number):
    if name == "derstandard":  # first half of a year, then the second
        return list(bench.derstandard(12 * number, 12 * number + 12))
    return list(bench.windows(name))[number : number + 2]


def jobs(name):
    size = 10 if name == "derstandard" else len(list(bench.windows(name))) - 1
    return [(name, n) for n in range(size)]


def members():
    """Member of the European Parliament behind each code of the cached votes."""
    file = DATA_INTERIM / "reach" / "ep-members.parquet"
    if not file.exists():
        file.parent.mkdir(exist_ok=True)
        found, codes = {}, bench.codes

        def keep(frame, layers):
            found["member"] = pd.factorize(frame[frame.layer.isin(layers)].actor)[1]
            return codes(frame, layers)

        bench.codes = keep
        try:
            fresh = bench.ep().reset_index(drop=True)
        finally:
            bench.codes = codes
        cached = pd.read_parquet(bench.CACHE / "ep.parquet")
        if not (fresh.actor.to_numpy() == cached.actor.to_numpy()).all():
            raise ValueError("The cached votes use other codes")
        pd.DataFrame({"member": np.asarray(found["member"])}).to_parquet(file)
    return pd.read_parquet(file).member.to_numpy()


def groups(panel, window):
    """Political group at the end of the training year."""
    from scripts.panel_sources import eu_path

    m = pd.read_csv(eu_path("group_memberships"))
    m = m[m.start_date <= f"{window}-12-31"].sort_values("start_date")
    m = m.drop_duplicates("member_id", keep="last").set_index("member_id")
    return pd.Series(members()[panel]).map(m.group_code).fillna("unknown").to_numpy()


def chile_relations():
    """One sign per article and pair of politicians. Relations of 2026 are filtered when reading."""
    use = ["article_id", "period", "from_aid", "to_aid", "from_type", "to_type", "sign"]
    e = pd.read_parquet(CHILE_RAW / "edges.parquet", columns=use, filters=[("period", "<", "2026")])
    e = e[(e.from_type == "roster_actor") & (e.to_type == "roster_actor")]
    e = e[e.from_aid != e.to_aid]
    e[["i", "j"]] = np.sort(e[["from_aid", "to_aid"]].to_numpy(int), axis=1)
    e = e.groupby(["period", "article_id", "i", "j"], as_index=False).sign.sum()
    return e.assign(sign=np.sign(e.sign), year=e.period.str[:4].astype(int))


def chile(scorer=scores):
    """Discovery case, without hidden votes."""
    a = pd.read_parquet(CHILE_RAW / "articles_text_v5.parquet", columns=["article_id", "title"])
    text = a.title.fillna("").str.lower().str.normalize("NFKD")
    text = text.str.encode("ascii", "ignore").str.decode("ascii")
    hits = pd.DataFrame({k: text.str.contains(p) for k, p in bench.CHILE.items()})
    a["layer"] = hits.idxmax(axis=1).where(hits.sum(axis=1) == 1)
    a = pd.concat([a[["article_id", "layer"]], hits], axis=1)
    e = chile_relations().merge(a, on="article_id")
    ids = np.unique(e[["i", "j"]])
    e["i"], e["j"] = np.searchsorted(ids, e.i), np.searchsorted(ids, e.j)
    noise, rng = weights(ids), np.random.default_rng(0)
    labels = pd.read_csv(DATA_INTERIM / "chile_coalitions.csv", usecols=["aid", "period", "pole"])

    def matrix(d, value):
        m = np.zeros((len(ids), len(ids)), np.float32)
        np.add.at(m, (d.i.to_numpy(), d.j.to_numpy()), value)
        return m + m.T

    rows, boot, kept = [], [], []
    for start in range(2016, 2026, 2):
        past, after = e[e.year < start], e[e.year.between(start, start + 1) & (e.sign != 0)]
        met = matrix(past, 1) > 0  # neutral relations count as history
        signs = past[past.sign != 0]
        linked = (matrix(signs, 1) > 0).astype(np.float32)
        pole = labels[labels.period == f"{start}H1"].set_index("aid").pole.reindex(ids)
        pole = pole.to_numpy(object)
        known = pd.notna(pole)
        same = np.where(known[:, None] & known, pole[:, None] == pole, np.nan).astype(float)
        for topic in bench.CHILE:
            train = signs[~signs[topic]]
            test = after[after.layer == topic]
            signed, count = matrix(train, train.sign.to_numpy(np.float32)), matrix(train, 1)
            y = np.sign(matrix(test, test.sign.to_numpy(np.float32)))
            out = evaluate(
                scorer(centred(signed, count), count), met, linked @ linked, degrees(count) > 0, y, noise, rng,
                {"same": same}, save=CAP,
            )  # fmt: skip
            rows += [(start, topic, 0, 0.0, *r) for r in out[0]]
            boot += out[1]
            kept += [k.assign(window=start, topic=topic, draw=0, level=0.0) for k in out[2]]
    return rows, boot, pd.concat(kept)


# ---------------------------------------------------------------- report

COLUMNS = ["window", "topic", "draw", "level", "bin", "model", "agree", "conflict", "auc"]
CONTRASTS = [
    ("axis", "tendency"),
    ("two", "axis"),
    ("axis", "three"),
    ("axis_signs", "tendency_signs"),
    ("axis_signs", "three_signs"),
    ("two_signs", "axis_signs"),
]


def between_windows(gap, weight, window):
    """Would other windows agree? The interval of the resampled actors does not say it.

    Number of windows, how many are above zero, and a 95% interval that leaves one out at a time.
    """
    code = np.unique(window, return_inverse=True)[1]
    k = code.max() + 1
    alone = [np.average(gap[code == c], weights=weight[code == c]) for c in range(k)]
    out = {"windows": k, "windows_above": int(np.sum(np.array(alone) > 0))}
    if k > 2:
        rest = [np.average(gap[code != c], weights=weight[code != c]) for c in range(k)]
        margin = np.sqrt((k - 1) * np.var(rest)) * student.ppf(0.975, k - 1)
        mean = np.average(gap, weights=weight)
        out |= {"window_low": mean - margin, "window_high": mean + margin}
    return out


def summarise(name, rows, boot, models=MODELS, contrasts=CONTRASTS):
    """Weighted means over cells. Each cell counts by its harmonic number of cases."""
    d, noise = pd.DataFrame(rows, columns=COLUMNS), np.array(boot)
    d["weight"] = balance(d.agree, d.conflict)
    out = []
    for b in BINS:
        value, draws, cells, size = {}, {}, {}, None
        for m in models:
            at = ((d.bin == b) & (d.model == m)).to_numpy()
            if not at.any():
                break
            w, window = d.weight[at].to_numpy(), d.window[at].to_numpy()
            cells[m] = d.auc[at].to_numpy()
            value[m] = np.average(cells[m], weights=w)
            draws[m] = pooled(noise[at])
            size = {"pairs": int((d.agree + d.conflict)[at].sum()), "cells": int(at.sum())}
            size["conflict_share"] = d.conflict[at].sum() / size["pairs"]
        if size is None:
            continue
        for m, mean in value.items():
            low, high = np.quantile(draws[m], [0.025, 0.975])
            out.append({"what": m, "value": mean, "low": low, "high": high, "bin": b} | size)
        for m, n in contrasts:
            low, high = np.quantile(draws[m] - draws[n], [0.025, 0.975])
            row = {"what": f"{m} - {n}", "value": value[m] - value[n], "low": low, "high": high}
            out.append(row | {"bin": b} | size | between_windows(cells[m] - cells[n], w, window))
    return pd.DataFrame(out).assign(dataset=name)


def verdict(t):
    """The decision rules of the protocol and the harder first one of its amendment."""
    v = t.set_index(["bin", "what"])

    def above(b, what):
        return (b, what) in v.index and bool(v.low[b, what] > 0)

    h1, far = above("0", "axis - tendency"), above("0", "axis - three")
    near = above("10+", "two - axis")
    found = {"H1": h1, "H2": h1 and near, "H2 strict": h1 and near and far}
    return found | {"H1 amended": h1 and far}


def publish(name, parts, design, began):
    """Aggregates in docs, pairs in the private folder, and the verdict on screen."""
    rows, boot = [r for p in parts for r in p[0]], [b for p in parts for b in p[1]]
    kept = [p[2] for p in parts if p[2] is not None]
    tail = f"{name}-{design}" if design else name
    if kept:
        pd.concat(kept).to_parquet(DATA_INTERIM / "reach" / f"{tail}-pairs.parquet")
    table = summarise(name, rows, boot)
    table.to_csv(OUT / f"{tail}.csv", index=False, float_format="%.4f")
    wide = table[table.what.isin(MODELS)].pivot(index="bin", columns="what", values="value")
    print(f"\n{tail}: {len(rows) // len(MODELS)} cells, {time.time() - began:.0f} s")
    print(wide.loc[[b for b in BINS if b in wide.index], MODELS].round(3).to_string())
    gaps = table[table.what.str.contains(" - ")]
    print(gaps[["bin", "what", "value", "low", "high", "pairs", "cells"]].round(3).to_string())
    print(verdict(table), flush=True)


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    (DATA_INTERIM / "reach").mkdir(exist_ok=True)
    for name in names:
        began = time.time()
        if name == "ep":
            members()
        if name == "chile":
            parts = [chile()]
        else:
            # About 1 GB per process in DerStandard.
            with ProcessPoolExecutor(4) as pool:
                parts = list(pool.map(transition, jobs(name)))
        publish(name, parts, "", began)


if __name__ == "__main__":
    main(sys.argv[1:])

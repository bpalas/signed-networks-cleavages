"""Experiment 01c: signs of unseen DerStandard dyads from the previous quarter.

Protocol in docs/research/experiments/01c-derstandard/protocol.md. Individual-level
intermediates stay under results/. Only aggregates are written to docs/.
"""

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_array
from scipy.sparse.linalg import LinearOperator, eigsh
from signed_roles.paths import ROOT
from signed_roles.runner import julia_executable

from scripts.derstandard_01c_data import MONTHS, OUT, TOPICS, read

DOCS = ROOT / "docs" / "research" / "experiments" / "01c-derstandard"
WORK = ROOT / "results" / "derstandard-01c"
GRID = np.arange(-100, 101) / 100
TAUS = (1.0, 0.0, 0.25, 4.0, 16.0, None)  # None leaves the matrix unnormalised.
SMOOTH = (5, 1, 20)
BETAS = (0.1, 0.35)
MIN_VOTES, PSEUDO, REPS = 5, 5, 500


def quarter(year, q):
    """Index of a quarter counted from 2013Q1."""
    return (year - 2013) * 4 + q - 1


def label(q):
    return f"{2013 + q // 4}T{q % 4 + 1}"


def months(q):
    return range(3 * q, 3 * q + 3)


def mask(topics):
    return -1 if topics is None else sum(1 << TOPICS.index(t) for t in topics)


def votes(block, topics=None):
    """Votes of some months with their comment, author and article."""
    parts = []
    comments = 0
    for m in block:
        offset = read(OUT, m, "offset")
        size = np.diff(offset)
        keep = np.ones(len(size), bool)
        if topics is not None:
            keep = np.isin(read(OUT, m, "topic"), [TOPICS.index(t) for t in topics])
        each = np.repeat(keep, size)
        code = np.repeat(np.arange(len(size)), size) + comments
        comments += len(size)
        parts.append(
            (
                read(OUT, m, "voter")[each],
                read(OUT, m, "sign")[each],
                code[each],
                np.repeat(read(OUT, m, "author"), size)[each],
            )
        )
    return tuple(np.concatenate(x) for x in zip(*parts, strict=True))


def actors_of(voter, author, directed, minimum):
    ids = [voter]
    if directed:
        ids.append(author[author >= 0])
    out = []
    for x in ids:
        actor, count = np.unique(x, return_counts=True)
        out.append(actor[count >= minimum])
    return np.unique(np.concatenate(out))


# Pair extraction


def run_pairs(
    folder,
    q,
    *,
    directed=False,
    train_topics=None,
    target_topics=None,
    max_pairs=20_000_000,
    sample=200_000,
    beta=False,
    seed=61,
):
    """Call the Julia kernel for the target quarter `q` with training quarter q - 1."""
    folder.mkdir(parents=True, exist_ok=True)
    voter, _, _, author = votes(months(q - 1), train_topics)
    panel = actors_of(voter, author, directed, MIN_VOTES)
    voter, _, _, author = votes(months(q), target_topics)
    universe = np.union1d(panel, actors_of(voter, author, directed, 1))
    size = max(int(read(OUT, m, "voter").max(initial=0)) for m in range(MONTHS)) + 1
    size = max(size, max(int(read(OUT, m, "author").max(initial=0)) for m in range(MONTHS)) + 1)
    index = np.full(size, -1, "i4")
    index[universe] = np.arange(len(universe))
    index.tofile(folder / "universe.i32")
    np.isin(universe, panel).astype("u1").tofile(folder / "panel.u8")
    job = {
        "data": OUT.resolve(),
        "directed": int(directed),
        "start": 3 * q,
        "stop": 3 * q + 3,
        "train_start": 3 * (q - 1),
        "train_topics": mask(train_topics),
        "target_topics": mask(target_topics),
        "max_pairs": max_pairs,
        "sample": sample,
        "beta": int(beta),
        "seed": seed,
    }
    (folder / "job.txt").write_text("".join(f"{k}={v}\n" for k, v in job.items()))
    subprocess.run(
        [
            julia_executable(),
            f"--threads={min(8, os.cpu_count())}",
            str(ROOT / "julia" / "derstandard_pairs.jl"),
            str(folder),
        ],
        check=True,
    )
    return universe, np.isin(universe, panel)


class Pairs:
    """Unseen signed dyads of the target block written by the kernel."""

    def __init__(self, folder):
        def load(name, kind):
            return np.fromfile(folder / name, kind)

        self.i, self.j = load("i.i32", "i4"), load("j.i32", "i4")
        self.y = np.where(load("s.i16", "i2") > 0, 1, -1).astype("i1")
        self.path_sum = load("path_sum.i32", "i4")
        self.path_n = load("path_n.i32", "i4")
        self.sample = load("sample.i64", "i8")
        self.who, self.article = load("who.i32", "i4"), load("article.i32", "i4")
        self.vote = load("vote.i8", "i1")
        lines = (folder / "counts.txt").read_text().split()
        self.counts = {k: int(v) for k, v in (x.split("=") for x in lines)}


# Actor features


def centred(voter, sign, comment, n):
    """Sparse actor x comment matrix of votes centred on the comment mean."""
    code = np.unique(comment, return_inverse=True)[1]
    mean = np.bincount(code, sign) / np.bincount(code)
    values = (sign - mean[code]).astype("f4")
    return csr_array((values, (voter, code)), shape=(n, code.max() + 1))


def covote_matrix(x, block=2000):
    """Dense X X' with zero diagonal, built by rows to bound memory."""
    n = x.shape[0]
    a = np.empty((n, n), "f4")
    transposed = x.T.tocsr()
    for s in range(0, n, block):
        a[s : s + block] = (x[s : s + block] @ transposed).toarray()
    np.fill_diagonal(a, 0)
    return a


class Covotes:
    """The same matrix as covote_matrix, applied without ever storing it."""

    def __init__(self, x):
        self.x, self.t = x, x.T.tocsr()
        self.diagonal = np.asarray(x.multiply(x).sum(axis=1), "f8").ravel()

    def __matmul__(self, v):
        return self.x @ (self.t @ v) - self.diagonal * v

    def degrees(self, block=2000):
        out = [
            np.asarray(abs(self.x[s : s + block] @ self.t).sum(axis=1), "f8").ravel()
            for s in range(0, self.x.shape[0], block)
        ]
        return np.concatenate(out) - self.diagonal


def author_matrix(voter, sign, comment, author, n):
    """Symmetrised signed voter-author sum of centred votes, a different relation."""
    code = np.unique(comment, return_inverse=True)[1]
    mean = np.bincount(code, sign) / np.bincount(code)
    ok = (author >= 0) & (voter != author)
    values = (sign - mean[code])[ok]
    a = csr_array((values, (voter[ok], author[ok])), shape=(n, n))
    return (a + a.T).tocsr().astype("f4")


def degrees(a, block=2000):
    if isinstance(a, Covotes):
        return a.degrees(block)
    if isinstance(a, np.ndarray):
        return np.concatenate(
            [np.abs(a[s : s + block]).sum(axis=1, dtype="f8") for s in range(0, len(a), block)]
        )
    return np.asarray(abs(a).sum(axis=1), "f8").ravel()


def leading(a, degree, tau):
    """Leading eigenvector of the degree-regularised matrix, zero for isolated actors."""
    n = len(degree)
    active = degree > 1e-6
    scale = np.zeros(n)
    if tau is None:
        scale[active] = 1
    else:
        scale[active] = 1 / np.sqrt(degree[active] + tau * degree[active].mean())

    def matvec(v):
        return scale * (a @ (scale * v.ravel()).astype("f4"))

    start = np.random.default_rng(61).standard_normal(n) * active
    _, vectors = eigsh(
        LinearOperator((n, n), matvec, dtype="f8"), k=1, which="LA", v0=start, tol=1e-6
    )
    x = vectors[:, 0] * scale
    x[abs(x) < 1e-10] = 0
    return x


def pcd(a, mean_degree, init, penalty):
    """panel_communities.pcd on the degree-scaled matrix, without copying it."""
    z = init.astype(float).copy()
    dense = a if isinstance(a, np.ndarray) else None
    h = np.asarray(a @ z.astype("f4"), "f8") / mean_degree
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
                if dense is not None:
                    h += (best - old) / mean_degree * dense[i]
                else:
                    s, e = a.indptr[i], a.indptr[i + 1]
                    h[a.indices[s:e]] += (best - old) / mean_degree * a.data[s:e]
                z[i] = best
                moved = True
            counts[int(z[i])] += 1
        if not moved:
            break
    return z


def bit_rows(path, n):
    return np.fromfile(path, "u8").reshape(n, (n + 63) // 64)


def unpack(rows, n):
    return np.unpackbits(rows.view("u1"), axis=1, bitorder="little")[:, :n].astype("i1")


def graph_support(folder, z, block=2000):
    """Training degree and signed agreement of each actor's side with its neighbours."""
    n = len(z)
    p, q = bit_rows(folder / "P.u64", n), bit_rows(folder / "N.u64", n)
    degree, h = np.zeros(n), np.zeros(n)
    positive = 0
    side = z.astype("f4")
    for s in range(0, n, block):
        a, b = unpack(p[s : s + block], n), unpack(q[s : s + block], n)
        degree[s : s + block] = a.sum(axis=1) + b.sum(axis=1)
        h[s : s + block] = (a - b).astype("f4") @ side
        positive += int(a.sum())
    majority = 1 if 2 * positive >= degree.sum() else -1
    return degree, z * h, majority


def frustration(folder, names, init, restarts=5):
    """Two groups minimising frustrated edges by single moves, best of several starts."""
    n = len(init)
    p, q = (bit_rows(folder / name, n) for name in names)
    active = np.flatnonzero(np.bitwise_count(p | q).sum(axis=1))
    t = np.empty((len(active), len(active)), "i1")
    for s in range(0, len(active), 2000):
        rows = active[s : s + 2000]
        t[s : s + 2000] = (unpack(p[rows], n) - unpack(q[rows], n))[:, active]
    rng = np.random.default_rng(62)
    starts = [np.where(init[active] < 0, -1, 1)]
    starts += [rng.choice([-1, 1], len(active)) for _ in range(restarts)]
    best, chosen = None, None
    for z in starts:
        z = z.astype("i4")
        h = np.zeros(len(z), "i4")
        for s in range(0, len(z), 2000):
            h[s : s + 2000] = t[s : s + 2000].astype("f4") @ z.astype("f4")
        for _ in range(100):
            frustrated = np.flatnonzero(z * h < 0)
            if not len(frustrated):
                break
            for i in rng.permutation(frustrated):
                if z[i] * h[i] < 0:
                    z[i] = -z[i]
                    h += 2 * z[i] * t[i]
        energy = -int((z * h).sum(dtype="i8"))
        if best is None or energy < best:
            best, chosen = energy, z.copy()
    out = np.zeros(n)
    out[active] = chosen
    return out


def rates(voter, sign, author, n, directed):
    """Shrunk mean vote of each voter and, for the directed relation, of each author."""

    def shrunk(ids, values):
        return np.bincount(ids, values, n) / (np.bincount(ids, minlength=n) + PSEUDO)

    given = shrunk(voter, sign)
    if not directed:
        return given, given
    ok = author >= 0
    return given, shrunk(author[ok], sign[ok])


class Features:
    """Everything learned in the training quarter, on the indices of one universe."""

    def __init__(
        self,
        folder,
        universe,
        panel,
        q,
        *,
        directed=False,
        train_topics=None,
        taus=TAUS,
        betas=BETAS,
        frustrated=False,
    ):
        n = len(universe)
        voter, sign, comment, author = votes(months(q - 1), train_topics)
        index = np.full(max(universe.max(), author.max(), voter.max()) + 1, -1)
        index[universe[panel]] = np.flatnonzero(panel)
        author = np.where(author >= 0, index[np.maximum(author, 0)], -1)
        voter = index[voter]
        ok = voter >= 0
        voter, sign, comment, author = voter[ok], sign[ok].astype("f8"), comment[ok], author[ok]
        self.rate_i, self.rate_j = rates(voter, sign, author, n, directed)
        if directed:
            a = author_matrix(voter, sign, comment, author, n)
        else:
            x = centred(voter, sign, comment, n)
            # Only the community search needs the rows of a dense matrix.
            a = covote_matrix(x) if betas else Covotes(x)
        degree = degrees(a)
        self.x = {tau: leading(a, degree, tau) for tau in taus}
        self.z = {tau: np.sign(x).astype("i1") for tau, x in self.x.items()}
        mean = degree[degree > 1e-6].mean()
        self.g = {}
        for beta in betas:
            out = np.zeros(n, "i1")
            active = degree > 1e-6
            init = self.z[1.0].astype(float)
            out[active] = pcd(a, mean, init, beta)[active]
            self.g[beta] = out
        del a
        self.degree, self.agreement, self.majority = graph_support(folder, self.z[1.0])
        self.h = None
        if frustrated:
            self.h = frustration(folder, ("BP.u64", "BN.u64"), self.z[1.0]).astype("i1")

    def support(self, k):
        return np.maximum(0, self.agreement) / (self.degree + k)


# Forecasts and metrics


def models(features, pairs):
    """{(model, hyperparameter): (score, forecast at ties)}. Sides are scores of +1 or -1."""
    i, j = pairs.i, pairs.j
    n = len(i)
    majority = features.majority
    agree = np.ones(n, "i1")

    def sides(z):
        return (z[i] * z[j]).astype("f4")

    axis = sides(features.z[1.0])
    fallback = np.full(n, majority, "i1")
    out = {("A", None): (np.full(n, majority, "f4"), fallback)}
    out["B", None] = ((features.rate_i[i] * features.rate_j[j]).astype("f4"), agree)
    for tau, z in features.z.items():
        out["C" if tau == 1.0 else "D", tau] = (sides(z), fallback)
    for k in SMOOTH:
        neighbour = (pairs.path_sum / (pairs.path_n + k)).astype("f4")
        support = features.support(k).astype("f4")
        out["E", k] = (neighbour, agree)
        original = np.where(axis == 0, fallback, axis).astype("i1")
        out["F", k] = ((axis * support[i] * support[j] + neighbour) / 2, original)
    for beta, z in features.g.items():
        out["G", beta] = (sides(z), fallback)
    if features.h is not None:
        out["H*", None] = (sides(features.h), fallback)
    return out


SIGN_ONLY = ("A", "C", "D", "G", "H*")


def forecast(score, tie, threshold):
    return np.where(score > threshold, 1, np.where(score < threshold, -1, tie)).astype("i1")


def confusion(y, pred, weights=None):
    """Counts in the order true agree, false agree, false conflict, true conflict."""
    code = (pred < 0) * 2 + (y < 0)
    return np.bincount(code, weights, 4)


def threshold_confusions(y, score, tie, grid=GRID):
    """Confusion counts for every threshold in one pass over the pairs."""
    grid = grid.astype(score.dtype)  # compare at the precision of the scores
    below = np.searchsorted(grid, score, side="left")
    exact = grid[np.minimum(below, len(grid) - 1)] == score
    key = (below * 2 + exact) * 4 + (y < 0) * 2 + (tie < 0)
    table = np.bincount(key, minlength=(len(grid) + 1) * 8).reshape(-1, 2, 2, 2)
    out = np.zeros((len(grid), 4))
    for t in range(len(grid)):
        # Above the threshold: more grid values lie below the score, or it passes this one.
        above = table[t + 1 :].sum(axis=(0, 1))
        equal = table[t, 1]
        under = table[: t + 1].sum(axis=(0, 1)) - equal
        agree = above.sum(axis=1) + equal[:, 0]
        conflict = under.sum(axis=1) + equal[:, 1]
        out[t] = agree[0], agree[1], conflict[0], conflict[1]
    return out


def metrics(c):
    """Every reported measure from [..., tp, fp, fn, tn] with agreement as positive."""
    tp, fp, fn, tn = (np.asarray(c, "f8")[..., k] for k in range(4))
    with np.errstate(divide="ignore", invalid="ignore"):
        agree_precision, conflict_precision = tp / (tp + fp), tn / (tn + fn)
        agree_recall, conflict_recall = tp / (tp + fn), tn / (tn + fp)
        agree_f1 = 2 * tp / (2 * tp + fp + fn)
        conflict_f1 = 2 * tn / (2 * tn + fn + fp)
        total = tp + fp + fn + tn
        denominator = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
        mcc = np.where(denominator > 0, (tp * tn - fp * fn) / denominator, 0)
        return {
            "agree_precision": agree_precision,
            "conflict_precision": conflict_precision,
            "min_precision": np.minimum(agree_precision, conflict_precision),
            "agree_recall": agree_recall,
            "conflict_recall": conflict_recall,
            "agree_f1": agree_f1,
            "conflict_f1": conflict_f1,
            "macro_f1": (agree_f1 + conflict_f1) / 2,
            "balanced_accuracy": (agree_recall + conflict_recall) / 2,
            "accuracy": (tp + tn) / total,
            "mcc": mcc,
            "agree_share": (tp + fn) / total,
        }


def select(options, reference):
    """Best admissible option by minimum precision, balanced accuracy, threshold near zero.

    `options` holds (hyperparameter, threshold, confusion). `reference` is the balanced
    accuracy of the original axis. Returns None when nothing is admissible.
    """
    best, choice = None, None
    for hyper, threshold, c in options:
        m = metrics(c)
        ok = (
            m["agree_recall"] >= 0.40
            and m["conflict_recall"] >= 0.40
            and m["balanced_accuracy"] >= reference - 0.02
            and np.isfinite(m["min_precision"])
        )
        if not ok:
            continue
        key = (m["min_precision"], m["balanced_accuracy"], -abs(threshold or 0))
        if best is None or key > best:
            best, choice = key, (hyper, threshold)
    return choice


def defaults(name, table):
    hypers = [h for m, h in table if m == name]
    if name in ("E", "F"):
        return 5
    return hypers[0]


def decide(pairs, table, common):
    """Hyperparameter and threshold of every model, from validation pairs only."""
    y = pairs.y[common]
    axis, tie = table["C", 1.0]
    reference = metrics(confusion(y, forecast(axis[common], tie[common], 0)))["balanced_accuracy"]
    rules = {}
    for name in dict.fromkeys(m for m, _ in table):
        options = []
        for (model, hyper), (score, tie) in table.items():
            if model != name:
                continue
            if name in SIGN_ONLY:
                options.append((hyper, 0.0, confusion(y, forecast(score[common], tie[common], 0))))
            else:
                grid = threshold_confusions(y, score[common], tie[common])
                options += [(hyper, float(t), c) for t, c in zip(GRID, grid, strict=True)]
        chosen = select(options, reference)
        rules[name, "zero"] = (defaults(name, table), 0.0)
        rules[name, "selected"] = chosen or (defaults(name, table), 0.0)
    return rules


def forecasts(table, rules):
    """Forecast vector of every (model, rule), identical rules listed for both names."""
    for (name, rule), (hyper, threshold) in rules.items():
        score, tie = table[name, hyper]
        yield name, rule, hyper, threshold, score, forecast(score, tie, score.dtype.type(threshold))


def bootstrap(pairs, preds, common, n_actors, reps=REPS, seed=63):
    """Metrics under joint resampling of actors and articles, on the sampled pairs.

    `preds` holds one forecast vector per configuration over all emitted pairs.
    Returns an array of reps x configurations x confusion counts.
    """
    sample = pairs.sample
    keep = common[sample]
    i, j = pairs.i[sample], pairs.j[sample]
    preds = [p[sample] < 0 for p in preds]
    article = np.unique(pairs.article, return_inverse=True)[1]
    rng = np.random.default_rng(seed)
    out = np.zeros((reps, len(preds), 4))
    for r in range(reps):
        actor = rng.exponential(size=n_actors)
        by_article = rng.exponential(size=article.max() + 1)
        total = np.bincount(pairs.who, by_article[article] * pairs.vote, len(sample))
        weight = actor[i] * actor[j] * keep * (total != 0)
        negative = total < 0
        for k, pred in enumerate(preds):
            out[r, k] = np.bincount(pred * 2 + negative, weight, 4)
    return out


def interval(values):
    finite = values[np.isfinite(values)]
    return tuple(np.quantile(finite, [0.025, 0.975])) if len(finite) else (np.nan, np.nan)


def evaluate(pairs, table, rules, n_actors, *, reps=REPS):
    """Rows of point metrics with 95 % intervals on the common pairs and on own coverage."""
    common = table["C", 1.0][0] != 0
    built = list(forecasts(table, rules))
    y = pairs.y[common]
    draws = None
    if reps:
        draws = bootstrap(pairs, [b[5] for b in built], common, n_actors, reps)
    total = pairs.counts["new_signed"]
    scale = pairs.counts["emitted"] / max(pairs.counts["eligible"], 1)
    actors = len(np.union1d(pairs.i[common], pairs.j[common]))
    position = {(b[0], b[1]): k for k, b in enumerate(built)}
    rows = []
    for k, (name, rule, hyper, threshold, score, pred) in enumerate(built):
        own = score != 0 if name in ("C", "D", "G", "H*") else np.ones(len(pred), bool)
        for scope, use in (("common", common), ("own", own)):
            c = confusion(pairs.y[use], pred[use])
            row = {
                "model": name,
                "rule": rule,
                "scope": scope,
                "hyper": "raw" if name == "D" and hyper is None else hyper,
                "threshold": threshold,
                "pairs": int(use.sum()),
                "new_pairs": total,
                "coverage": use.sum() / scale / total,
                "actors": actors if scope == "common" else np.nan,
                "tp": int(c[0]),
                "fp": int(c[1]),
                "fn": int(c[2]),
                "tn": int(c[3]),
                **{key: float(v) for key, v in metrics(c).items()},
            }
            if scope == "common" and draws is not None:
                sampled = metrics(draws[:, k])
                for key, values in sampled.items():
                    row[key + "_low"], row[key + "_high"] = interval(values)
                for other in ("B", "C", "E"):
                    base = position[other, "selected"]
                    delta = sampled["min_precision"] - metrics(draws[:, base])["min_precision"]
                    reference = confusion(y, built[base][5][common])
                    row[f"gain_vs_{other}"] = row["min_precision"] - float(
                        metrics(reference)["min_precision"]
                    )
                    row[f"gain_vs_{other}_low"], row[f"gain_vs_{other}_high"] = interval(delta)
            rows.append(row)
    return pd.DataFrame(rows)


def curves(pairs, table, rules, features):
    """Precision when the least confident pairs are left out."""
    common = table["C", 1.0][0] != 0
    x = np.abs(features.x[1.0])
    for name, rule, _, threshold, score, pred in forecasts(table, rules):
        if rule != "selected" or name not in ("B", "C", "E", "F"):
            continue
        if name == "C":
            confidence = (x[pairs.i] * x[pairs.j]).astype("f4")
        else:
            confidence = np.abs(score - threshold)
        order = np.argsort(-confidence[common], kind="stable")
        y, p = pairs.y[common][order], pred[common][order]
        for share in (0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
            size = max(1, int(share * len(y)))
            m = metrics(confusion(y[:size], p[:size]))
            yield {
                "model": name,
                "share": share,
                "pairs": size,
                **{k: float(v) for k, v in m.items()},
            }


# Experiments


def block(
    name,
    q,
    *,
    directed=False,
    train_topics=None,
    target_topics=None,
    max_pairs=20_000_000,
    sample=200_000,
    frustrated=False,
    **options,
):
    """Pairs and features of target quarter q. Temporary files are removed afterwards."""
    folder = WORK / name
    try:
        universe, panel = run_pairs(
            folder,
            q,
            directed=directed,
            train_topics=train_topics,
            target_topics=target_topics,
            max_pairs=max_pairs,
            sample=sample,
            beta=frustrated,
        )
        pairs = Pairs(folder)
        features = Features(
            folder,
            universe,
            panel,
            q,
            directed=directed,
            train_topics=train_topics,
            frustrated=frustrated,
            **options,
        )
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return pairs, features, universe, panel


def pilot(directed=False):
    """Validate on 2019Q2, freeze the rules and test on 2019Q3."""
    relation = "voter_author" if directed else "covote"
    rules, rows, coverage, shapes = None, [], [], []
    for split, q in (("validation", quarter(2019, 2)), ("test", quarter(2019, 3))):
        pairs, features, universe, panel = block(
            f"{relation}-{split}", q, directed=directed, frustrated=True
        )
        table = models(features, pairs)
        common = table["C", 1.0][0] != 0
        if rules is None:
            rules = decide(pairs, table, common)
        head = {"relation": relation, "split": split, "train": label(q - 1), "target": label(q)}
        frame = evaluate(pairs, table, rules, len(universe))
        rows.append(frame.assign(**head))
        shapes += [dict(head, **row) for row in curves(pairs, table, rules, features)]
        coverage.append(
            dict(
                head,
                universe=len(universe),
                panel=int(panel.sum()),
                **pairs.counts,
                common_pairs=int(common.sum()),
                sampled=len(pairs.sample),
                agree_share_common=float((pairs.y[common] > 0).mean()),
            )
        )
        print(split, coverage[-1], flush=True)
    return pd.concat(rows), pd.DataFrame(coverage), pd.DataFrame(shapes), rules


def ordered(frame):
    first = [c for c in ("relation", "split", "train", "target") if c in frame]
    return frame[first + [c for c in frame if c not in first]]


def write(frame, name):
    DOCS.mkdir(parents=True, exist_ok=True)
    ordered(frame).to_csv(DOCS / name, index=False, float_format="%.6f")


def temporal():
    """Each target quarter uses rules chosen one quarter earlier. 2022Q2-Q4 stay closed."""
    last = quarter(2022, 1)
    frozen = json.loads((WORK / "rules.json").read_text())["covote"]
    taus = tuple(dict.fromkeys([1.0, frozen["D|selected"][0]]))
    previous, rows = None, []
    path = DOCS / "temporal-results.csv"
    first = quarter(2013, 2)
    if path.exists():
        # Resume: recompute the last written quarter only to recover its rules.
        stored = pd.read_csv(path)
        rows.append(stored)
        written = set(stored.target)
        first = max(q for q in range(first, last + 1) if label(q) in written)
    for q in range(first, last + 1):
        pairs, features, universe, _ = block(
            f"temporal-{q}", q, max_pairs=3_000_000, sample=100_000, taus=taus, betas=()
        )
        table = models(features, pairs)
        rules = decide(pairs, table, table["C", 1.0][0] != 0)
        if previous is not None:
            frame = evaluate(pairs, table, previous, len(universe), reps=200)
            frame = frame[frame.scope == "common"]
            rows.append(frame.assign(train=label(q - 1), target=label(q)))
            write(pd.concat(rows), path.name)
        previous = rules
        print(label(q), pairs.counts, flush=True)


def topic_transfer():
    """Source topics in one quarter, one held topic in the next, same pairs for every source."""
    groups = {t: [t] for t in TOPICS}
    rows = []
    cache = {}
    thresholds = {}
    for split, q in (("validation", quarter(2019, 2)), ("test", quarter(2019, 3))):
        sources = dict(groups, all=None, inland_international=["inland", "international"])
        sources["sport_web"] = ["sport", "web"]
        sources.update({f"without_{t}": [s for s in TOPICS if s != t] for t in TOPICS})
        universe_q = None
        for target in TOPICS:
            folder = WORK / f"topic-{split}-{target}"
            try:
                universe, panel = run_pairs(folder, q, target_topics=[target], max_pairs=3_000_000)
                pairs = Pairs(folder)
                sides = {}
                for name, source in sources.items():
                    if name.startswith("without_") and name != f"without_{target}":
                        continue
                    key = (split, name)
                    if key not in cache:
                        cache[key] = source_sides(q, source)
                    actors, z, rate = cache[key]
                    full_z, full_rate = np.zeros(len(universe), "i1"), np.zeros(len(universe))
                    _, a, b = np.intersect1d(universe, actors, return_indices=True)
                    full_z[a], full_rate[a] = z[b], rate[b]
                    full_z[~panel], full_rate[~panel] = 0, 0
                    sides[name] = full_z, full_rate
                universe_q = len(universe)
                rows += transfer_rows(pairs, sides, split, q, target, universe_q, thresholds)
            finally:
                shutil.rmtree(folder, ignore_errors=True)
            print(split, target, pairs.counts, flush=True)
    write(pd.DataFrame(rows), "topic-transfer.csv")


def source_sides(q, topics):
    """Original axis and voting rates learned in q - 1 from some topics."""
    voter, sign, comment, author = votes(months(q - 1), topics)
    actors = actors_of(voter, author, False, MIN_VOTES)
    index = np.full(voter.max() + 1, -1)
    index[actors] = np.arange(len(actors))
    voter = index[voter]
    ok = voter >= 0
    voter, sign, comment = voter[ok], sign[ok].astype("f8"), comment[ok]
    a = covote_matrix(centred(voter, sign, comment, len(actors)))
    z = np.sign(leading(a, degrees(a), 1.0)).astype("i1")
    rate, _ = rates(voter, sign, voter, len(actors), False)
    return actors, z, rate


def transfer_rows(pairs, sides, split, q, target, n_actors, thresholds):
    """Every source on the pairs that all sources can classify, and on its own coverage."""
    i, j = pairs.i, pairs.j
    scores = {name: (z[i] * z[j]).astype("f4") for name, (z, _) in sides.items()}
    common = np.logical_and.reduce([s != 0 for s in scores.values()])
    preds = {name: np.where(s >= 0, 1, -1).astype("i1") for name, s in scores.items()}
    _, rate = sides["all"]
    control = (rate[i] * rate[j]).astype("f4")
    agree = np.ones(len(i), "i1")
    preds["rates_zero"] = forecast(control, agree, 0)
    scores["rates_zero"] = scores["all"]
    if split == "validation":
        grid = threshold_confusions(pairs.y[common], control[common], agree[common])
        options = [(None, float(t), c) for t, c in zip(GRID, grid, strict=True)]
        chosen = select(options, 0.5)
        thresholds[target] = chosen[1] if chosen else 0.0
    preds["rates_selected"] = forecast(control, agree, thresholds[target])
    scores["rates_selected"] = scores["all"]
    names = list(preds)
    draws = bootstrap(pairs, [preds[n] for n in names], common, n_actors, reps=200)
    scale = pairs.counts["emitted"] / max(pairs.counts["eligible"], 1)
    for k, name in enumerate(names):
        sampled = metrics(draws[:, k])
        for scope, use in (("common", common), ("own", scores[name] != 0)):
            c = confusion(pairs.y[use], preds[name][use])
            row = {
                "split": split,
                "train": label(q - 1),
                "target": label(q),
                "target_topic": target,
                "source": name,
                "scope": scope,
                "pairs": int(use.sum()),
                "new_pairs": pairs.counts["new_signed"],
                "coverage": use.sum() / scale / pairs.counts["new_signed"],
                "tp": int(c[0]),
                "fp": int(c[1]),
                "fn": int(c[2]),
                "tn": int(c[3]),
                **{key: float(v) for key, v in metrics(c).items()},
            }
            if scope == "common":
                for key in ("agree_precision", "conflict_precision", "balanced_accuracy"):
                    row[key + "_low"], row[key + "_high"] = interval(sampled[key])
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["pilot", "directed", "temporal", "topics"])
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    if args.stage in ("pilot", "directed"):
        directed = args.stage == "directed"
        rows, coverage, shapes, rules = pilot(directed)
        suffix = "-voter-author" if directed else ""
        write(rows, f"metrics{suffix}.csv")
        write(coverage, f"coverage{suffix}.csv")
        write(shapes, f"curves{suffix}.csv")
        path = WORK / "rules.json"
        stored = json.loads(path.read_text()) if path.exists() else {}
        relation = "voter_author" if directed else "covote"
        stored[relation] = {f"{m}|{r}": v for (m, r), v in rules.items()}
        path.write_text(json.dumps(stored, indent=1))
        Path(DOCS / "rules.json").write_text(json.dumps(stored, indent=1) + "\n")
    elif args.stage == "temporal":
        temporal()
    else:
        topic_transfer()

"""One versus two latent axes of disagreement in Birdwatch 2021 (exploratory, aggregates only)."""

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from multiprocessing import get_context

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import svds

from scripts.birdwatch_topics import TOPICS
from scripts.birdwatch_transfer import read, source
from scripts.un_transfer import holm

RIDGE_BIAS = (0.15, 0.5, 1.5, 4.0)
RIDGE_AXES = (0.03, 0.1, 0.3, 1.0, 2.0, 4.0, 1e6)  # the last one switches an axis off


@dataclass
class Fit:
    mean: float
    rater_bias: np.ndarray
    note_bias: np.ndarray
    raters: np.ndarray
    notes: np.ndarray
    ridge: tuple

    def predict(self, u, n):
        axes = (self.raters[u] * self.notes[n]).sum(axis=1)
        return self.mean + self.rater_bias[u] + self.note_bias[n] + axes


def ridge(groups, size, x, y, penalty):
    """One ridge regression per group, by elimination across all groups at once.

    Groups without data stay at zero. Penalties are positive, so no pivoting is needed.
    """
    k = x.shape[1]
    columns = list(x.T)
    gram = {}
    for i in range(k):
        for j in range(i, k):
            gram[i, j] = np.bincount(groups, columns[i] * columns[j], size)
        gram[i, i] += penalty[i]
    right = [np.bincount(groups, c * y, size) for c in columns]
    for i in range(k):
        for j in range(i + 1, k):
            ratio = gram[i, j] / gram[i, i]
            for m in range(j, k):
                gram[j, m] -= ratio * gram[i, m]
            right[j] -= ratio * right[i]
    out = np.empty((size, k))
    for i in reversed(range(k)):
        for j in range(i + 1, k):
            right[i] -= gram[i, j] * out[:, j]
        out[:, i] = right[i] / gram[i, i]
    return out


def factorize(u, n, y, shape, rank, bias, axes, steps=40, tol=1e-3):
    """Alternating least squares, started from the leading residual directions.

    axes holds one penalty per axis, so a model with more axes contains the smaller ones.
    """
    raters, notes = np.zeros((shape[0], rank)), np.zeros((shape[1], rank))
    rb, nb, mean = np.zeros(shape[0]), np.zeros(shape[1]), y.mean()
    ones = np.ones((len(y), 1))
    for _ in range(10):
        rb = ridge(u, shape[0], ones, y - mean - nb[n], [bias])[:, 0]
        nb = ridge(n, shape[1], ones, y - mean - rb[u], [bias])[:, 0]
        mean = (y - rb[u] - nb[n]).mean()
    if rank:
        rest = csr_matrix((y - mean - rb[u] - nb[n], (u, n)), shape=shape)
        left, size, right = svds(rest, k=rank, v0=np.ones(min(shape)))
        # svds gives no order guarantee. The leading direction must meet the first penalty.
        order = np.argsort(-size)
        raters, notes = (left * np.sqrt(size))[:, order], (right.T * np.sqrt(size))[:, order]
        penalty = [bias, *axes]
        last = None
        for _ in range(steps):
            b = ridge(u, shape[0], np.column_stack([ones, notes[n]]), y - mean - nb[n], penalty)
            rb, raters = b[:, 0], b[:, 1:]
            b = ridge(n, shape[1], np.column_stack([ones, raters[u]]), y - mean - rb[u], penalty)
            nb, notes = b[:, 0], b[:, 1:]
            guess = rb[u] + nb[n] + (raters[u] * notes[n]).sum(axis=1)
            mean = (y - guess).mean()
            if last is not None and np.abs(guess - last).max() < tol:
                break
            last = guess
    return Fit(mean, rb, nb, raters, notes, (bias, *axes))


def tuned(u, n, y, shape, ranks, rng):
    """Pick each rank's penalties on an inner split, then refit on all training votes."""
    inner = rng.random(len(y)) < 0.15
    a, b = ~inner, inner

    def loss(rank, bias, axes):
        fit = factorize(u[a], n[a], y[a], shape, rank, bias, axes, steps=12, tol=1e-2)
        return ((y[b] - fit.predict(u[b], n[b])) ** 2).mean()

    bias = min(RIDGE_BIAS, key=lambda v: loss(0, v, ()))
    out, axes = {}, ()
    for rank in ranks:
        if rank:
            axes += (min(RIDGE_AXES, key=lambda v: loss(rank, bias, (*axes, v))),)
            # An axis tuned alone is shrunk too much once a real one joins. Revisit it.
            for i in range(rank - 1) if axes[-1] < RIDGE_AXES[-1] else ():
                options = [v for v in RIDGE_AXES if v <= axes[i]]
                axes = min(
                    [(*axes[:i], v, *axes[i + 1 :]) for v in options],
                    key=lambda v: loss(rank, bias, v),
                )
        out[rank] = factorize(u, n, y, shape, rank, bias, axes)
    return out


def core(frame, raters=10, notes=5):
    while True:
        size = len(frame)
        frame = frame[frame.groupby("noteId").vote.transform("size") >= notes]
        frame = frame[frame.groupby("participantId").vote.transform("size") >= raters]
        if len(frame) == size:
            return frame


def dimension(u, n, y, shape, seed, folds=5, upto=3):
    """Squared error of every vote when held out, by rank."""
    rng = np.random.default_rng(seed)
    fold = rng.permutation(len(y)) % folds
    loss = np.empty((len(y), upto + 1))
    for k in range(folds):
        a, b = fold != k, fold == k
        for j, fit in enumerate(tuned(u[a], n[a], y[a], shape, range(upto + 1), rng).values()):
            loss[b, j] = (y[b] - fit.predict(u[b], n[b])) ** 2
    return loss


def interval(gain, cluster, seed, draws=2000):
    """Cluster bootstrap of a mean over votes."""
    size = cluster.max() + 1
    total, count = np.bincount(cluster, gain, size), np.bincount(cluster, minlength=size)
    pick = np.random.default_rng(seed).integers(size, size=(draws, size))
    return np.percentile(total[pick].sum(axis=1) / count[pick].sum(axis=1), [2.5, 97.5])


def halves_loss(fit, axes, u, n, y, size, halves):
    """Fit notes on one half with raters frozen. Mean squared error on the other half."""
    x = np.column_stack([np.ones(len(u)), axes[u]])
    rest = y - fit.mean - fit.rater_bias[u]
    penalty = fit.ridge[: 1 + axes.shape[1]]
    total = count = 0
    for half in halves:
        for a in (half, ~half):
            beta = ridge(n[a], size, x[a], rest[a], penalty)
            total += ((rest[~a] - (x[~a] * beta[n[~a]]).sum(axis=1)) ** 2).sum()
            count += (~a).sum()
    return total / count


def coincidence(axes, u, n, y, size):
    """Balanced pairwise accuracy per note, from rater positions alone."""
    out = np.full(size, np.nan)
    for k in range(size):
        rows = np.flatnonzero(n == k)
        if len(rows) < 3 or np.ptp(y[rows]) == 0:
            continue
        i, j = np.triu_indices(len(rows), 1)
        same = y[rows][i] == y[rows][j]
        score = (axes[u[rows][i]] * axes[u[rows][j]]).sum(axis=1)
        hit = np.where(score == 0, 0.5, (score > 0) == same)
        if same.any():
            out[k] = (hit[same].mean() + hit[~same].mean()) / 2
    return out


def held_topic(train, test, seed, draws, splits, stop=None):
    """train and test are (rater, note, vote) with a shared rater index.

    With stop, permutations end after that many reach the observed gain. The
    sequential p-value (Besag and Clifford, 1991) stays valid.
    """
    (u, n, y, shape), (tu, tn, ty, size) = train, test
    rng = np.random.default_rng(seed)
    fits = tuned(u, n, y, shape, (0, 1, 2), rng)
    many = np.bincount(tn, minlength=size)[tn] >= 4
    a = tu[many], tn[many], ty[many]
    order = [np.lexsort((rng.random(many.sum()), a[1])) for _ in range(splits)]
    halves = []
    for o in order:
        half = np.zeros(len(o), dtype=bool)
        half[o] = (np.arange(len(o)) - np.searchsorted(a[1][o], a[1][o])) % 2 == 0
        halves.append(half)
    two = fits[2]
    e0 = halves_loss(fits[0], fits[0].raters, *a, size, halves)
    e1 = halves_loss(fits[1], fits[1].raters, *a, size, halves)
    first = halves_loss(two, two.raters[:, :1], *a, size, halves)
    e2 = halves_loss(two, two.raters, *a, size, halves)
    null, reached = [], 0
    while len(null) < draws and (stop is None or reached < stop):
        mixed = two.raters.copy()
        mixed[:, 1] = rng.permutation(mixed[:, 1])
        null.append(first - halves_loss(two, mixed, *a, size, halves))
        reached += null[-1] >= first - e2 - 1e-12
    p = reached / len(null) if stop and reached >= stop else (1 + reached) / (draws + 1)
    pair = np.array([coincidence(fits[k].raters, tu, tn, ty, size) for k in (1, 2)])
    pair = pair[:, np.isfinite(pair[0])]
    row = {
        "raters": shape[0],
        "notes": len(np.unique(a[1])),
        "votes": len(a[0]),
        "mse_0": e0,
        "mse_1": e1,
        "mse_first": first,
        "mse_2": e2,
        "gain_first": first - e2,
        "gain_best_single": e1 - e2,
        "null_mean": np.mean(null) if null else np.nan,
        "null_95": np.percentile(null, 95) if null else np.nan,
        "p": p,
        "pair_notes": pair.shape[1],
        "pair_1": pair[0].mean(),
        "pair_2": pair[1].mean(),
    }
    return row, pair


def codes(frame, raters=None):
    raters = pd.Index(sorted(frame.participantId.unique())) if raters is None else raters
    notes = pd.Index(sorted(frame.noteId.unique()))
    u, n = raters.get_indexer(frame.participantId), notes.get_indexer(frame.noteId)
    return u, n, (frame.vote.to_numpy() > 0).astype(float), (len(raters), len(notes)), raters


def panels(data):
    """Train and test votes per topic, removing every tweet that mentions it from training."""
    notes = read("notes", ["noteId", "tweetId", "summary"])
    text = notes.summary.fillna("").str.lower().str.replace(r"https?://\S+", " ", regex=True)
    hits = pd.DataFrame({k: text.str.contains(rf"\b(?:{p})\b") for k, p in TOPICS.items()})
    tweet = hits.groupby(notes.tweetId).any()
    alone = tweet.sum(axis=1).eq(1)
    out = []
    for topic in TOPICS:
        train = core(data[~data.tweetId.isin(tweet.index[tweet[topic]])])
        inside = notes.noteId[hits[topic] & notes.tweetId.isin(tweet.index[tweet[topic] & alone])]
        known = data.participantId.isin(train.participantId)
        out.append((train, data[data.noteId.isin(inside) & known]))
    return out


def topics(folds, seed, draws, splits, stop=None):
    rows, pairs = [], []
    for k, (train, test) in enumerate(folds):
        u, n, y, shape, raters = codes(train)
        tu, tn, ty, size, _ = codes(test, raters)
        row, pair = held_topic(
            (u, n, y, shape), (tu, tn, ty, size[1]), seed + k, draws, splits, stop
        )
        rows.append(row)
        pairs.append(pair)
    adjusted = holm(np.array([r["p"] for r in rows]))
    for row, p in zip(rows, adjusted, strict=True):
        row["holm"] = p
        row["passes"] = bool(p <= 0.05 and row["gain_best_single"] > 0)
    return rows, np.hstack(pairs)


def summarize(loss, u, n, seed):
    out = []
    for k in range(loss.shape[1] - 1):
        gain = loss[:, k] - loss[:, k + 1]
        a, b = interval(gain, n, seed), interval(gain, u, seed + 1)
        row = {"to_rank": k + 1, "mse": loss[:, k + 1].mean(), "gain": gain.mean()}
        row |= dict(
            zip(["note_low", "note_high", "rater_low", "rater_high"], [*a, *b], strict=True)
        )
        row["supported"] = bool(min(a[0], b[0]) > 0)
        out.append(row)
    return out


def ranks(frame, seed, shuffle=False, upto=3):
    u, n, y, shape, _ = codes(core(frame))
    if shuffle:
        y = np.random.default_rng(seed).permutation(y)
    return summarize(dimension(u, n, y, shape, seed, upto=upto), u, n, seed)


def plant(data, ratio, strength, seed):
    """Replace every vote, keeping who rated what. Leniency and note appeal also vary."""
    rng = np.random.default_rng(seed)
    u, n, _, shape, _ = codes(data)
    # The first axis has two camps and the second is a gradient, as in the 2026 paper.
    raters = np.column_stack(
        [
            rng.choice([-1, 1], shape[0]) * rng.normal(1, 0.3, shape[0]),
            ratio * rng.normal(size=shape[0]),
        ]
    )
    raters *= strength
    notes = rng.normal(size=(shape[1], 2))
    lean, appeal = rng.normal(0, 0.10, shape[0]), rng.normal(0, 0.18, shape[1])
    chance = 0.70 + lean[u] + appeal[n] + (raters[u] * notes[n]).sum(axis=1)
    vote = np.where(rng.random(len(u)) < np.clip(chance, 0.02, 0.98), 1, -1)
    return data.assign(vote=vote)


STATE = {}


def simulate(job):
    ratio, strength, seed, full, draws = job
    fake = plant(STATE["data"], ratio, strength, seed)
    first, second = ranks(fake, seed, upto=2)
    out = {"ratio": ratio, "strength": strength, "gain_1": first["gain"]}
    out |= {"gain_2": second["gain"], "part_1": second["supported"]}
    if full:
        # Votes share the index of the source, so folds only need the planted values.
        folds = [(fake.loc[a.index], fake.loc[b.index]) for a, b in STATE["folds"]]
        rows, pair = topics(folds, seed, draws, 5, stop=10)
        out |= {f"gain_{t}": r["gain_best_single"] for t, r in zip(TOPICS, rows, strict=True)}
        if draws:
            out |= {f"pass_{t}": r["passes"] for t, r in zip(TOPICS, rows, strict=True)}
            out["part_2"] = sum(r["passes"] for r in rows) >= 2
        out["pair_change"] = (pair[1] - pair[0]).mean()
    return out


def observed_topic(k):
    row, pair = topics([STATE["folds"][k]], 3000 + k, 999, 20)
    return row[0], pair


def power(pool, gain, out):
    """Calibrate the first axis only. The second plays no part in this choice."""
    grid = np.array([0.4, 0.5, 0.6, 0.8])
    jobs = [(0.0, s, 900 + r, False, 0) for s in grid for r in range(4)]
    gains = np.array([r["gain_1"] for r in pool.map(simulate, jobs)]).reshape(len(grid), 4)
    curve = gains.mean(axis=1)
    print("calibration", dict(zip(grid.tolist(), curve.round(4).tolist(), strict=True)))
    if not curve[0] <= gain <= curve[-1] or (np.diff(curve) < 0).any():
        raise ValueError("The calibration grid does not bracket the observed first axis")
    strength = float(np.interp(gain, curve, grid))
    # 100 one-axis draws give the reference for gains. The first 30 also run the full rule.
    plan = [(0.0, r, 199 if r < 30 else 0) for r in range(100)]
    plan += [(q, r, 199) for q, reps in ((0.5, 20), (0.86, 20), (1.0, 10)) for r in range(reps)]
    jobs = [(q, strength, 5000 + r, True, draws) for q, r, draws in plan]
    frame = pd.DataFrame(pool.map(simulate, jobs))
    one = frame.loc[frame.ratio.eq(0), ["gain_2", *(f"gain_{t}" for t in TOPICS)]]
    one.to_csv(f"{out}/birdwatch-axes-reference.csv", index=False, float_format="%.6f")
    table = frame.astype(float).groupby("ratio").mean().reset_index()
    table.to_csv(f"{out}/birdwatch-axes-power.csv", index=False, float_format="%.6f")
    print(table.T.to_string())


def compare(out):
    """Place the observed gains among simulations with a single axis."""
    one = pd.read_csv(f"{out}/birdwatch-axes-reference.csv")
    rows = pd.read_csv(f"{out}/birdwatch-axes-topics.csv", index_col="topic")
    null = one[[f"gain_{t}" for t in rows.index]].to_numpy()
    seen = rows.gain_best_single.to_numpy()
    rows["reference_95"] = np.percentile(null, 95, axis=0)
    rows["reference_p"] = (1 + (null >= seen).sum(axis=0)) / (len(null) + 1)
    rows["reference_holm"] = holm(rows.reference_p.to_numpy())
    rows.to_csv(f"{out}/birdwatch-axes-topics.csv", float_format="%.6f")
    print(rows[["mse_1", "gain_best_single", *rows.columns[-3:]]].to_string())


def observed(pool, out):
    real, null = pool.submit(ranks, STATE["data"], 1), pool.submit(ranks, STATE["data"], 1, True)
    rows, pairs = zip(*pool.map(observed_topic, range(len(TOPICS))), strict=True)
    table = pd.concat(
        [
            pd.DataFrame(real.result()).assign(votes="observed"),
            pd.DataFrame(null.result()).assign(votes="shuffled"),
        ]
    )
    table.to_csv(f"{out}/birdwatch-axes-rank.csv", index=False, float_format="%.6f")
    print(table.to_string())
    rows = pd.DataFrame(rows, index=pd.Index(TOPICS, name="topic"))
    rows["holm"] = holm(rows.p.to_numpy())
    rows["passes"] = (rows.holm <= 0.05) & (rows.gain_best_single > 0)
    rows.to_csv(f"{out}/birdwatch-axes-topics.csv", float_format="%.6f")
    print(rows.T.to_string())
    pair = np.hstack(pairs)
    change = pair[1] - pair[0]
    low, high = interval(change, np.arange(len(change)), 7)
    print("pairs", len(change), pair.mean(axis=1), change.mean(), low, high)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=["observed", "power", "compare"])
    parser.add_argument("--out", default="docs/research")
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() - 2))
    args = parser.parse_args()
    if args.part == "compare":
        return compare(args.out)
    data = source().reset_index(drop=True)
    STATE.update(data=data, folds=panels(data))
    with ProcessPoolExecutor(args.workers, mp_context=get_context("fork")) as pool:
        if args.part == "observed":
            observed(pool, args.out)
        else:
            power(pool, ranks(data, 1, upto=1)[0]["gain"], args.out)


if __name__ == "__main__":
    main()

"""One training partition, two held layers. Export only aggregate results."""

from itertools import combinations

import numpy as np
import pandas as pd

from scripts.birdwatch_topics import TOPICS, dataset
from scripts.birdwatch_transfer import table
from scripts.genre_transfer import GENRES, ratings, tables
from scripts.margin_transfer import path, predict
from scripts.un_transfer import holm


def score(z, x, seed):
    valid = (x == 1).any(axis=0) & (x == -1).any(axis=0) & (np.isfinite(x).sum(axis=0) >= 3)
    x = x[:, valid]
    used = np.isfinite(x).any(axis=1)
    row = {
        "objects": x.shape[1],
        "used": used.sum(),
        "p": 1.0,
        "informative": False,
        "score": np.nan,
        "reference": np.nan,
        "excess": np.nan,
    }
    if valid.any():
        draws, idx = path(z[None, :], x, seed)
        value = draws[idx, 0]
        ref = draws.mean()
        row.update(score=value, reference=ref, excess=value - ref)
        if np.ptp(draws) > 1e-12:
            row.update(p=(draws[:, 0] >= value - 1e-12).mean(), informative=True)
    return row, used


def joint(matrices, pair, seed):
    a, b = pair
    z = predict([x for k, x in matrices.items() if k not in pair])
    common = (z != 0) & np.isfinite(matrices[a]).any(axis=1) & np.isfinite(matrices[b]).any(axis=1)
    row = {
        "a": a,
        "b": b,
        "panel": len(z),
        "predicted": np.count_nonzero(z),
        "common": common.sum(),
        "smaller": min((z[common] > 0).sum(), (z[common] < 0).sum()),
    }
    both = np.ones(common.sum(), dtype=bool)
    for i, (key, target) in enumerate(zip("ab", pair, strict=True)):
        result, used = score(z[common], matrices[target][common], seed + i)
        both &= used
        row.update({key + "_" + name: v for name, v in result.items()})
    row["both_used"] = both.sum()
    row["p"] = max(row["a_p"], row["b_p"])
    row["min_excess"] = np.minimum(row["a_excess"], row["b_excess"])
    return row


def movies():
    data = ratings()
    n = data.groupby(["actor", "topic"]).size().unstack(fill_value=0).min(axis=1)
    panel = data[data.actor.isin(n[n.between(5, 9)].index)]
    matrices = tables(panel, GENRES, 5)
    return {k: x[:, np.isfinite(x).sum(axis=0) >= 30] for k, x in matrices.items()}


def training_actors(data, pair):
    if data.groupby("tweetId").layer.nunique().max() > 1:
        raise ValueError("Tweet spans layers")
    train = data[~data.layer.isin(pair)]
    count = train.groupby("participantId").layer.agg(["size", "nunique"])
    return count.index[(count["size"] >= 5) & (count["nunique"] >= 2)]


def bird(data, pair):
    actors = training_actors(data, pair)
    return {k: table(data[data.layer == k], actors) for k in TOPICS}


def run(sample):
    if sample == "crossed":
        data = dataset()
        held = data.layer.isin(("pandemic", "elections"))
        first = data.noteId == data.groupby("tweetId").noteId.transform("min")
        rows = []
        for subset, name in ((held, "one_test"), (~held, "one_train")):
            pair = ("pandemic", "elections")
            result = joint(bird(data[~subset | first], pair), pair, 22000)
            rows.append({**result, "sample": name})
        return pd.DataFrame(rows)
    if sample not in ("movies", "birdwatch", "one_note"):
        raise ValueError("Unknown sample")
    if sample == "movies":
        rows = [joint(movies(), GENRES[:2], 24000)]
    else:
        data = dataset()
        if sample == "one_note":
            data = data[data.noteId == data.groupby("tweetId").noteId.transform("min")]
        rows = [
            joint(bird(data, pair), pair, 22000 + 2 * i)
            for i, pair in enumerate(combinations(TOPICS, 2))
        ]
    frame = pd.DataFrame(rows)
    frame["holm"] = holm(frame.p)
    frame["passes"] = (frame.holm <= 0.05) & (frame.min_excess > 0)
    return frame.assign(sample=sample)


if __name__ == "__main__":
    import sys

    print(run(sys.argv[1]).to_csv(index=False, float_format="%.8f"), end="")

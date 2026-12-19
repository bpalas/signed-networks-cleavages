"""Independent Birdwatch reconstruction. Only aggregate cross-layer metrics are exported."""

import numpy as np
import pandas as pd
from signed_roles.sources import fetch, sha256

from scripts.margin_transfer import path, predict
from scripts.un_transfer import holm, permute, sensitivities

URL = "https://raw.githubusercontent.com/katyasmpsn/thesis/2c7e8d2468552cf5f8ab1906c6f369d8e5323566/data"
HASH = {
    "notes": "f2217166920d4d04650ca795160091a8f11f9dce692af73381974b4e31bb9722",
    "ratings": "e7bfce48d7ed7f3b86e04cc876e9197ad41fb6ee0fe4ee5a444987e397869110",
}
LAYERS = (
    "misleadingFactualError",
    "misleadingMissingImportantContext",
    "misleadingUnverifiedClaimAsFact",
    "multiple",
    "not_misleading",
)


def read(name, fields):
    file = fetch(
        f"{URL}/{name}-00000.tsv",
        "birdwatch_simpson",
        f"{name}.tsv",
        "Historical Birdwatch snapshot via Katya Simpson. Research aggregates only.",
    )
    if sha256(file) != HASH[name]:
        raise ValueError("Unexpected Birdwatch snapshot")
    return pd.read_csv(file, sep="\t", usecols=fields)


def classify(notes):
    flags = notes.filter(regex="^misleading")
    count = flags.sum(axis=1)
    if not count.eq(0).equals(notes.classification.eq("NOT_MISLEADING")):
        raise ValueError("Unrecognized note classification")
    return np.select(
        [count.eq(0), count.gt(1)],
        ["not_misleading", "multiple"],
        default=flags.idxmax(axis=1).to_numpy(dtype=object),
    )


def source():
    notes = read(
        "notes",
        lambda c: c in ("noteId", "tweetId", "classification") or c.startswith("misleading"),
    )
    notes["layer"] = classify(notes)
    data = read(
        "ratings", ["noteId", "participantId", "createdAtMillis", "version", "agree", "disagree"]
    )
    data = data[data.version.eq(1) & data.agree.ne(data.disagree)].copy()
    data["vote"] = data.agree - data.disagree
    data["date"] = pd.to_datetime(data.createdAtMillis, unit="ms", utc=True)
    data = data[data.date.between("2021-01-01", "2021-07-01", inclusive="left")]
    data = data.sort_values("date").drop_duplicates(["participantId", "noteId"], keep="last")
    return data.merge(notes[["noteId", "tweetId", "layer"]], on="noteId", validate="m:1")


def split(data, temporal):
    single = data.groupby("tweetId").layer.transform("nunique").eq(1)
    data = data[single & data.layer.isin(LAYERS)]
    if not temporal:
        return data, data
    early = data.date < pd.Timestamp("2021-04-01", tz="UTC")
    clean = early.groupby(data.tweetId).transform("nunique") == 1
    return data[early & clean], data[~early & clean]


def table(data, actors):
    return (
        data.pivot(index="participantId", columns="noteId", values="vote")
        .reindex(actors)
        .to_numpy(float)
    )


def evaluate(train, test, target, seed):
    train = train[train.layer != target]
    test = test[test.layer == target]
    if set(train.tweetId) & set(test.tweetId):
        raise ValueError("Tweet leaked across folds")
    exposure = train.groupby("participantId").layer.agg(["size", "nunique"])
    actors = exposure.index[(exposure["size"] >= 5) & (exposure["nunique"] >= 2)]
    inputs = [table(train[train.layer == k], actors) for k in LAYERS if k != target]
    pred = predict(inputs)
    responses = np.hstack(inputs)
    active = pred != 0
    v = table(test, actors)[active]
    z = pred[active]
    counts = np.isfinite(responses[active]).sum(axis=1)
    rate = (np.nanmean(responses[active], axis=1) + 1) / 2
    strata = 10 * np.minimum((rate * 5).astype(int), 4) + np.digitize(counts, [10, 20, 50])
    valid = (v == 1).any(axis=0) & (v == -1).any(axis=0) & (np.isfinite(v).sum(axis=0) >= 3)
    x = v[:, valid]
    row = {
        "layer": target,
        "training_panel": len(actors),
        "predicted": len(z),
        "smaller_camp": min((z < 0).sum(), (z > 0).sum()),
        "notes": v.shape[1],
        "evaluated": x.shape[1],
        "ratings": len(test),
        "used": np.isfinite(x).sum(),
    }
    mask = np.isfinite(x).astype(float)
    opposite = (x == 1).astype(float).T @ (x == -1).astype(float)
    row["common_pairs"] = np.triu(mask.T @ mask >= 2, 1).sum()
    row["movable_pairs"] = np.triu(opposite * opposite.T > 0, 1).sum()
    if not valid.any():
        return row
    draws, idx = path(z[None, :], x, seed)
    score = draws[idx, 0]
    # Baseline uses the training agreement frequency, keeping predicted camp sizes.
    low = 1 if rate[z > 0].mean() < rate[z < 0].mean() else -1
    ranks = np.argsort(
        rate + np.random.default_rng(seed + 200).random((100, len(z))) * 1e-10, axis=1
    )
    benchmark = np.full(ranks.shape, -low, dtype=float)
    np.put_along_axis(benchmark, ranks[:, : (z == low).sum()], low, axis=1)
    c, d, _ = sensitivities(benchmark, x)
    row["rate_only"] = ((c + d) / 2).mean()
    shuffled = permute(np.random.default_rng(seed + 100), z, strata)
    a, b, _ = sensitivities(shuffled, x)
    null = ((a + b) / 2).mean(axis=1)
    row.update(
        score=score,
        fixed_mean=draws.mean(),
        fixed_sd=draws.std(),
        fixed_p=(draws[:, 0] >= score - 1e-12).mean(),
        strata_mean=null.mean(),
        strata_p=(1 + (null >= score - 1e-12).sum()) / (len(null) + 1),
    )
    return row


def run(data, one_note=False):
    frames = []
    for temporal in (False, True):
        train, test = split(data, temporal)
        if one_note:

            def first(frame):
                chosen = frame.groupby("tweetId").noteId.transform("min")
                return frame[frame.noteId == chosen]

            train, test = first(train), first(test)
        rows = [evaluate(train, test, t, 1400 + 10 * temporal + i) for i, t in enumerate(LAYERS)]
        frame = pd.DataFrame(rows)
        frame["design"] = "past" if temporal else "current"
        for name in ["fixed", "strata"]:
            frame[name + "_holm"] = holm(frame[name + "_p"].fillna(1))
        frames.append(frame)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--one-note", action="store_true")
    print(
        run(source(), parser.parse_args().one_note).to_csv(index=False, float_format="%.8f"), end=""
    )

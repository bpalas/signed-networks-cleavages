"""Descriptive sensitivity to which Birdwatch note represents each tweet."""

import numpy as np
import pandas as pd

from scripts.birdwatch_topics import dataset
from scripts.birdwatch_transfer import table
from scripts.joint_transfer import bird, training_actors
from scripts.margin_transfer import predict
from scripts.un_transfer import sensitivities


def sample_notes(data, rng):
    notes = data[["tweetId", "noteId"]].drop_duplicates()
    selected = notes.iloc[rng.permutation(len(notes))].drop_duplicates("tweetId")
    return data[data.noteId.isin(selected.noteId)]


def experiment(data, reps=200):
    pair = ("pandemic", "elections")
    rng = np.random.default_rng(27181)
    for i in range(reps):
        matrices = bird(sample_notes(data, rng), pair)
        z = predict([x for key, x in matrices.items() if key not in pair])
        mask = (
            (z != 0)
            & np.isfinite(matrices[pair[0]]).any(axis=1)
            & np.isfinite(matrices[pair[1]]).any(axis=1)
        )
        row = {"draw": i, "common": mask.sum()}
        for k in pair:
            same, diff, valid = sensitivities(z[None, mask], matrices[k][mask])
            row[k] = ((same + diff) / 2).mean()
            row[k + "_notes"] = valid.sum()
        yield row


def matched(data):
    pair = ("pandemic", "elections")
    reduced = data[data.noteId == data.groupby("tweetId").noteId.transform("min")]
    forecasts = {}
    for name, frame in (("full", data), ("one_train", reduced)):
        matrices = bird(frame, pair)
        z = predict([x for key, x in matrices.items() if key not in pair])
        forecasts[name] = pd.Series(z, index=training_actors(frame, pair))
    shared = pd.DataFrame(forecasts).replace(0, np.nan).dropna()
    held = {k: table(data[data.layer == k], shared.index) for k in pair}
    mask = np.logical_and.reduce([np.isfinite(v).any(axis=1) for v in held.values()])
    shared = shared.loc[mask]
    changed = (shared.full != shared.one_train).to_numpy()
    if changed.sum() > len(shared) / 2:
        changed = ~changed
    for key, votes in held.items():
        same, diff, valid = sensitivities(shared.to_numpy().T, votes[mask])
        full, reduced_score = ((same + diff) / 2).mean(axis=1)
        yield {
            "topic": key,
            "actors": len(shared),
            "changed": changed.sum(),
            "notes_with_changed": np.isfinite(votes[mask][changed][:, valid]).any(axis=0).sum(),
            "votes_changed": np.isfinite(votes[mask][changed][:, valid]).sum(),
            "votes": np.isfinite(votes[mask][:, valid]).sum(),
            "notes": valid.sum(),
            "full": full,
            "one_train": reduced_score,
        }


if __name__ == "__main__":
    import sys

    rows = matched(dataset()) if "--matched" in sys.argv else experiment(dataset())
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.8f"), end="")

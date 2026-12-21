"""Post-hoc test restricted to pairs without a shared training note."""

import numpy as np
import pandas as pd

from scripts.birdwatch_topics import TOPICS, dataset
from scripts.birdwatch_transfer import prepare_fold, split
from scripts.margin_transfer import path
from scripts.un_transfer import holm


def unseen_score(train, x, z):
    mask = np.isfinite(train).astype(float)
    new = (mask @ mask.T) == 0
    rows = []
    for k, column in enumerate(x.T):
        ids = np.flatnonzero(np.isfinite(column))
        i, j = np.triu_indices(len(ids), 1)
        rows.extend((a, b, k) for a, b in zip(ids[i], ids[j], strict=True) if new[a, b])
    if not rows:
        raise ValueError("No unseen pairs")
    i, j, k = np.array(rows).T
    predicted = z[i] == z[j]

    def score(v):
        same = v[i, k] == v[j, k]
        if same.all() or not same.any():
            return 0.5
        return (predicted[same].mean() + (~predicted[~same]).mean()) / 2

    return score


def run_new(data):
    rows = []
    for i, target in enumerate(TOPICS):
        _, _, _, train, x, z = prepare_fold(data, data, target, TOPICS)
        score = unseen_score(train, x, z)
        draws, idx = path(z[None, :], x, 1400 + i, statistic=score)
        observed = draws[idx, 0]
        rows.append(
            {
                "layer": target,
                "score": observed,
                "reference": draws.mean(),
                "sd": draws.std(),
                "p": (draws[:, 0] >= observed - 1e-12).mean(),
            }
        )
    frame = pd.DataFrame(rows)
    frame["holm"] = holm(frame.p)
    return frame


if __name__ == "__main__":
    data, _ = split(dataset(), False, TOPICS)
    print(run_new(data).to_csv(index=False, float_format="%.8f"), end="")

"""Remove each topic while keeping the full-model actor panel fixed."""

import numpy as np
import pandas as pd

from scripts.topic_power import dimensions
from scripts.vote_replication import axes, panels, project, supreme_court, united_nations


def influence(dataset, topics, layers):
    scores = np.array([[axes(x.T @ x) for x in map(project, pair)] for pair in layers])
    for j, topic in enumerate(topics):
        before, after = np.delete(scores, j, axis=0).transpose(1, 0, 2, 3)
        change = dimensions(after) - dimensions(before)
        yield {
            "dataset": dataset,
            "excluded": topic,
            "removed_before": layers[j][0].shape[1],
            "removed_after": layers[j][1].shape[1],
            "delta_standard": change[0],
            "delta_regularized": change[1],
        }


if __name__ == "__main__":
    rows = []
    for name, source in [("UN", united_nations), ("SCOTUS", supreme_court)]:
        topics, layers, _ = panels(source())
        rows.extend(influence(name, topics, layers))
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.6f"), end="")

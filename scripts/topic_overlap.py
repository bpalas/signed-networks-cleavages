"""Count shared actors before comparing axes in the published Chile panel."""

import argparse
from itertools import combinations
from pathlib import Path

import pandas as pd


def overlap(edges, topics, degree):
    rows = []
    for date, window in edges.groupby("window"):
        actors = {topic: set() for topic in topics}
        for topic, layer in window.groupby("macro_topic"):
            counts = pd.concat([layer.actor_1, layer.actor_2]).value_counts()
            actors[topic] = set(counts[counts >= degree].index)
        common = len(set.intersection(*actors.values()))
        for left, right in combinations(topics, 2):
            rows.append((date, degree, left, right, common, len(actors[left] & actors[right])))
    return pd.DataFrame(rows, columns=["period", "degree", "left", "right", "all", "pair"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path)
    args = parser.parse_args()
    data = pd.read_parquet(args.parquet)
    data = data[~data.macro_topic.isin(["otro", "no_politico"])]
    frames = []
    for period in (data.semester, data.semester.str[:4]):
        # Recompute each pair's majority after aggregating interactions in the window.
        totals = data.groupby([period.rename("window"), "macro_topic", "actor_1", "actor_2"])[
            ["n_pos", "n_neg"]
        ].sum()
        edges = totals[totals.max(axis=1) > 0.6 * totals.sum(axis=1)].reset_index()
        for degree in (1, 3):
            frames.append(overlap(edges, sorted(data.macro_topic.unique()), degree))
    print(pd.concat(frames).to_csv(index=False), end="")


if __name__ == "__main__":
    main()

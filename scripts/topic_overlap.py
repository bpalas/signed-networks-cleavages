"""Count shared actors before comparing axes in the published Chile panel."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from signed_roles.annotations import write_topics
from signed_roles.network import SignedNetwork
from signed_roles.paths import DATA_PROCESSED


def largest_component(layer):
    names = pd.Index(pd.unique(pd.concat([layer.actor_1, layer.actor_2])))
    u = names.get_indexer(layer.actor_1)
    v = names.get_indexer(layer.actor_2)
    graph = coo_matrix((layer.n_pos + layer.n_neg, (u, v)), shape=(len(names), len(names)))
    _, labels = connected_components(graph, directed=False)
    largest = pd.Series(labels).value_counts().idxmax()
    return set(names[labels == largest])


def overlap(edges, topics, degree, transitions=False):
    rows = []
    previous = None
    previous_date = None
    previous_connected = None
    for date, window in edges.groupby("window"):
        actors = {topic: set() for topic in topics}
        connected = {topic: set() for topic in topics}
        for topic, layer in window.groupby("macro_topic"):
            counts = pd.concat([layer.actor_1, layer.actor_2]).value_counts()
            actors[topic] = set(counts[counts >= degree].index)
            if transitions:
                connected[topic] = actors[topic] & largest_component(layer)
        if transitions:
            if previous is not None and int(date) == int(previous_date) + 1:
                shared = {key: actors[key] & previous[key] for key in topics}
                core = {key: connected[key] & previous_connected[key] for key in topics}
                for a, b, c in combinations(topics, 3):
                    size = len(shared[a] & shared[b] & shared[c])
                    in_core = len(core[a] & core[b] & core[c])
                    rows.append((previous_date, date, degree, a, b, c, size, in_core))
            previous_connected = connected
            previous, previous_date = actors, date
            continue
        common = len(set.intersection(*actors.values()))
        for left, right in combinations(topics, 2):
            rows.append((date, degree, left, right, common, len(actors[left] & actors[right])))
    if transitions:
        return pd.DataFrame(
            rows, columns=["start", "end", "degree", "a", "b", "c", "actors", "connected"]
        )
    return pd.DataFrame(rows, columns=["period", "degree", "left", "right", "all", "pair"])


def export_panel(edges, row):
    topics = [row.a, row.b, row.c]
    selected = edges[edges.window.isin([row.start, row.end]) & edges.macro_topic.isin(topics)]
    layers = []
    for _, layer in selected.groupby(["window", "macro_topic"]):
        component = largest_component(layer)
        layers.append(layer[layer.actor_1.isin(component)])
    panel = pd.concat(layers, ignore_index=True)
    names = pd.Index(sorted(set(panel.actor_1) | set(panel.actor_2)))
    first = names.get_indexer(panel.actor_1)
    second = names.get_indexer(panel.actor_2)
    frame = pd.DataFrame(
        {
            "u": np.minimum(first, second),
            "v": np.maximum(first, second),
            "sign": (panel.n_pos > panel.n_neg).astype(int) * 2 - 1,
            "t": panel.window.astype(int),
            "topic": panel.macro_topic,
            "weight": 1.0,
        }
    )
    # The pooled companion counts each retained topic once, dropping tied pairs.
    pooled = frame.groupby(["t", "u", "v"], as_index=False).sign.sum()
    pooled = pooled[pooled.sign != 0].copy()
    pooled["weight"] = pooled.sign.abs()
    pooled["sign"] = pooled.sign.clip(-1, 1)
    meta = {
        "network_id": "-".join(["chile", str(row.start), *topics]),
        "domain": "politics",
        "source": "signed-cleavage-chile, annual topic majorities",
        "builder": "scripts/topic_overlap.py",
    }
    graph = SignedNetwork.from_edges(pooled, names.tolist(), meta)
    write_topics(graph.write(DATA_PROCESSED / "chile_panels"), frame)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parquet", type=Path)
    parser.add_argument(
        "--transitions",
        action="store_true",
        help="Three topics over consecutive complete calendar years",
    )
    parser.add_argument(
        "--export",
        action="store_true",
        help="Export degree-3 panels with at least 20 shared actors",
    )
    args = parser.parse_args()
    if args.export and not args.transitions:
        parser.error("--export requires --transitions")
    data = pd.read_parquet(args.parquet)
    data = data[~data.macro_topic.isin(["otro", "no_politico"])]
    frames = []
    periods = [data.semester, data.semester.str[:4]]
    if args.transitions:
        years = data.semester.str[:4]
        full = data.groupby(years).semester.transform("nunique") == 2
        data = data[full]
        periods = [years[full]]
    for period in periods:
        # Recompute each pair's majority after aggregating interactions in the window.
        totals = data.groupby([period.rename("window"), "macro_topic", "actor_1", "actor_2"])[
            ["n_pos", "n_neg"]
        ].sum()
        edges = totals[totals.max(axis=1) > 0.6 * totals.sum(axis=1)].reset_index()
        for degree in (1, 3):
            frames.append(
                overlap(edges, sorted(data.macro_topic.unique()), degree, args.transitions)
            )
    result = pd.concat(frames)
    if args.export:
        for row in result.query("degree == 3 and connected >= 20").itertuples():
            export_panel(edges, row)
    print(result.to_csv(index=False), end="")


if __name__ == "__main__":
    main()

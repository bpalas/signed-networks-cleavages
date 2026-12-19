"""Held-category predictions on disjoint MovieLens 1M movies (aggregate output only)."""

from concurrent.futures import ProcessPoolExecutor
from io import BytesIO

import numpy as np
import pandas as pd
from signed_roles.sources import fetch, sha256

from scripts.margin_transfer import assess
from scripts.robustness import alignment
from scripts.un_transfer import adjacency, axis, consensus, holm

ROOT = (
    "https://raw.githubusercontent.com/wesm/pydata-book/"
    "a892791ce5a3831134cfa2989033ecbb9289f1ea/datasets/movielens/"
)
DIGEST = {
    "movies": "12d56985213881321ac5e64c82d7c926a1333f9b10003974144763f073aeeb4e",
    "ratings": "506d64ca44484487c11dc2d9a28de5c54948213e6b96285e298afe28d6ea4e0f",
}
GENRES = ("Action", "Adventure", "Comedy", "Crime", "Drama", "Horror")


def source(name):
    f = fetch(
        ROOT + name + ".dat",
        "movielens1m",
        name + ".dat",
        "GroupLens MovieLens 1M, research only; do not redistribute. See dataset README.",
    )
    if sha256(f) != DIGEST[name]:
        raise ValueError("Unexpected MovieLens file")
    return f


def ratings():
    with source("movies").open(encoding="latin1") as f:
        genres = {int(row.split("::")[0]): row.strip().split("::")[-1].split("|")[0] for row in f}
    raw = source("ratings").read_bytes().replace(b"::", b",")
    df = pd.read_csv(BytesIO(raw), names=["actor", "event", "rating", "timestamp"])
    df["topic"] = df.event.map(genres)
    return df[df.topic.isin(GENRES)].copy()


def tables(data, topics, minimum):
    counts = (
        data.groupby(["actor", "topic"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=topics, fill_value=0)
    )
    actors = counts.index[counts.min(axis=1) >= minimum]
    x = data[data.actor.isin(actors)].copy()
    x["choice"] = np.sign(x.rating - 3).replace(0, np.nan)
    if x.groupby("event").topic.nunique().max() != 1:
        raise ValueError("Movie assigned to several topics")
    return {
        g: x[x.topic == g]
        .pivot(index="actor", columns="event", values="choice")
        .reindex(actors)
        .to_numpy(float)
        for g in topics
    }


def forecast(vectors):
    raw = np.stack(vectors)
    norms = np.linalg.norm(raw, axis=1, keepdims=True)
    if np.any(norms == 0):
        raise ValueError("No axis")
    unit = raw / norms
    return consensus(unit.T @ unit), alignment(raw)


def evaluate_panel(job):
    name, indices, minimum, data, seed = job
    matrices = {g: x[indices] for g, x in data.items()}
    matrices = {g: x[:, np.isfinite(x).sum(axis=0) >= minimum] for g, x in matrices.items()}
    vectors = {g: axis(adjacency(x)) for g, x in matrices.items()}
    rows = []
    for i, (topic, x) in enumerate(matrices.items()):
        pred, a = forecast([v for g, v in vectors.items() if g != topic])
        row = next(assess("MovieLens", "pooled", topic, [pred], x, seed + i))
        row.update(panel=name, alignment=a, nonzero=np.count_nonzero(pred))
        rows.append(row)
    return rows


def experiment():
    data = tables(ratings(), GENRES, 10)
    n = len(data[GENRES[0]])
    a, b = np.array_split(np.random.default_rng(848).permutation(n), 2)
    jobs = [
        ("full", np.arange(n), 30, data, 11000),
        ("half1", a, 15, data, 12000),
        ("half2", b, 15, data, 13000),
    ]
    with ProcessPoolExecutor(max_workers=3) as pool:
        df = pd.DataFrame(row for group in pool.map(evaluate_panel, jobs) for row in group)
    for _, part in df.groupby(df.panel == "full"):
        df.loc[part.index, "holm"] = holm(part.p.fillna(1))
    return df


if __name__ == "__main__":
    print(experiment().to_csv(index=False, float_format="%.8f"), end="")

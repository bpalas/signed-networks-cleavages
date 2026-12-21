"""Paired finite-sample recovery in temporal signed layers."""

import argparse

import numpy as np
import pandas as pd

METHODS = ("single", "topics", "time", "pool", "recent")
N = 64


def panel(rng, shared, persistence, error):
    # Time x topic x actor. Independent chains for non-shared topics.
    state = rng.choice([-1, 1], (3, N))
    history = []
    for t in range(3):
        if t:
            state = state * np.where(rng.random(state.shape) < (1 - persistence) / 2, -1, 1)
        history.append(state.copy())
    labels = np.array(history)
    labels[:, :shared] = labels[:, 0:1].copy()
    graph = np.zeros((3, 3, N, N))
    pairs = np.triu_indices(N, 1)
    for t in range(3):
        for j in range(3):
            idx = rng.choice(len(pairs[0]), 2 * N, replace=False)
            u, v = pairs[0][idx], pairs[1][idx]
            z = labels[t, j]
            signs = z[u] * z[v] * np.where(rng.random(len(u)) < error, -1, 1)
            graph[t, j, u, v] = graph[t, j, v, u] = signs
    return graph, labels


def predict(graph):
    sums = graph.sum(axis=1)
    matrices = np.stack(
        [
            graph[-1, 0],
            sums[-1],
            graph[:, 0].sum(axis=0),
            sums.sum(axis=0),
            sums[0] + 2 * sums[1] + 4 * sums[2],
        ]
    )
    degree = np.abs(matrices).sum(axis=-1)
    scale = 1 / np.sqrt(np.maximum(degree + degree.mean(axis=-1, keepdims=True), 1e-12))
    values, vectors = np.linalg.eigh(matrices * scale[:, :, None] * scale[:, None, :])
    # Abstain on non-unique eigendirections and zero coordinates.
    scores = vectors[:, :, -1]
    scores[values[:, -1] - values[:, -2] < 1e-9] = 0
    return np.where(abs(scores) < 1e-10, 0, np.sign(scores))


def summarize(shared, persistence, error, reps):
    samples = []
    for i in range(reps):
        # Common draws across conditions, independent across replicates.
        graph, labels = panel(np.random.default_rng([724, i]), shared, persistence, error)
        samples.append(abs(predict(graph) @ labels[-1, 0]) / N)
    scores = np.array(samples)
    out = {"shared": shared, "persistence": persistence, "error": error, "reps": reps}
    for k, name in enumerate(METHODS):
        out[name] = scores[:, k].mean()
        out[name + "_se"] = scores[:, k].std(ddof=1) / np.sqrt(reps)
    for a, b in [(1, 2), (3, 1), (3, 2), (4, 3)]:
        diff = scores[:, a] - scores[:, b]
        key = METHODS[a] + "_minus_" + METHODS[b]
        out[key] = diff.mean()
        out[key + "_se"] = diff.std(ddof=1) / np.sqrt(reps)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reps", type=int, default=200)
    args = parser.parse_args()
    if args.reps < 2:
        parser.error("At least two replicates required")
    frame = pd.DataFrame(
        summarize(k, p, e, args.reps)
        for k in [1, 2, 3]
        for p in [0, 0.75, 1]
        for e in [0.2, 0.3, 0.4, 0.5]
    )
    print(frame.to_csv(index=False, float_format="%.6f"), end="")

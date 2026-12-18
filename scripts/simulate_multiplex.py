"""Paired controls for temporal and cross-topic prediction of signed edges."""

import argparse

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from signed_roles.annotations import write_topics
from signed_roles.network import SignedNetwork
from signed_roles.paths import DATA_PROCESSED

NODES = 400
BREAK = 4
TOPICS = ("A", "B", "C")
SCENARIOS = ("stable", "realignment", "crosscut", "convergence", "noise")


def simulate(seed, scenario):
    rng = np.random.default_rng(seed)
    # The four combinations occur equally often, so the two axes are orthogonal.
    groups = rng.permutation(np.arange(NODES) % 4)
    original = np.where(groups < 2, 1, -1)
    alternative = np.where(groups % 2 == 0, 1, -1)
    endpoints = np.triu_indices(NODES, 1)
    layers, truth = [], []
    for t in range(2 * BREAK):
        # Disjoint pairs within a period prevent direct leakage into the held-out topic.
        samples = rng.choice(len(endpoints[0]), (len(TOPICS), 3000), replace=False)
        for topic, sample in zip(TOPICS, samples, strict=True):
            changed = scenario == "realignment" or (scenario == "crosscut" and topic == "C")
            use_alternative = changed and t >= BREAK
            if scenario == "convergence":
                use_alternative = topic == "C" and t < BREAK
            axis = alternative if use_alternative else original
            u, v = endpoints[0][sample], endpoints[1][sample]
            flip_rate = 0.5 if scenario == "noise" else 0.15
            errors = np.where(rng.random(len(u)) < flip_rate, -1, 1)
            signs = axis[u] * axis[v] * errors
            layers.append(
                pd.DataFrame(
                    {
                        "u": u,
                        "v": v,
                        "t": t,
                        "topic": topic,
                        "weight": 1.0,
                        "sign": signs,
                    }
                )
            )
            truth.append(
                pd.DataFrame(
                    {
                        "node": np.arange(NODES),
                        "t": t,
                        "topic": topic,
                        "block": 0 if scenario == "noise" else axis,
                    }
                )
            )
    return pd.concat(layers, ignore_index=True), pd.concat(truth, ignore_index=True)


def leading_sides(edges):
    matrix = csr_matrix((edges.sign.astype(float), (edges.u, edges.v)), shape=(NODES, NODES))
    _, vectors = eigsh(matrix + matrix.T, k=1, which="LA", v0=np.ones(NODES))
    return np.where(vectors[:, 0] >= 0, 1, -1)


def evaluate(layers):
    previous = None
    previous_target = None
    for t, period in layers.groupby("t"):
        current = leading_sides(period[period.topic != "C"])
        target = period[period.topic == "C"]
        for source, axis in (
            ("same_period", current),
            ("previous_period", previous),
            ("own_history", previous_target),
        ):
            if axis is None:
                continue
            predicted = axis[target.u] * axis[target.v]
            accuracy = (predicted == target.sign).groupby(target.sign).mean().mean()
            yield t, source, accuracy
        previous = current
        previous_target = leading_sides(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=10)
    parser.add_argument(
        "--save-all", action="store_true", help="Write Arrow networks for every seed"
    )
    args = parser.parse_args()
    if args.seeds < 1:
        parser.error("--seeds must be positive")
    directory = DATA_PROCESSED / "synthetic"
    rows = []
    for scenario in SCENARIOS:
        for seed in range(args.seeds):
            layers, truth = simulate(seed, scenario)
            if seed == 0 or args.save_all:
                name = f"multiplex-{scenario}-s{seed}"
                meta = {
                    "network_id": name,
                    "domain": "synthetic",
                    "source": f"paired multiplex controls, seed {seed}",
                    "builder": "scripts/simulate_multiplex.py",
                }
                network = SignedNetwork.from_edges(layers, list(map(str, range(NODES))), meta)
                write_topics(network.write(directory), layers)
                truth.to_parquet(directory / f"{name}.truth.parquet", index=False)
            for t, source, score in evaluate(layers):
                rows.append((scenario, seed, t, source, score))
    results = pd.DataFrame(rows, columns=["scenario", "seed", "t", "source", "balanced_accuracy"])
    results.to_csv(directory / "multiplex-scores.csv", index=False)
    print(
        results.pivot_table(
            index=["scenario", "t"], columns="source", values="balanced_accuracy"
        ).round(3)
    )


if __name__ == "__main__":
    main()

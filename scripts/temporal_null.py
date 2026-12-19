"""Conditional persistent-axis reference for overlapping two-year topic panels."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import false_discovery_control
from signed_roles.annotations import read_companion
from signed_roles.network import SignedNetwork

from scripts.topic_power import adjacency, dimensions, leading, positions


def load_panels(paths):
    frames = []
    panels = {}
    for path in sorted(paths):
        network = SignedNetwork.read(path)
        data = read_companion(path, "topics")
        labels = np.array(network.labels)
        a, b = labels[data.u], labels[data.v]
        data["u"], data["v"] = np.where(a < b, a, b), np.where(a < b, b, a)
        topics = tuple(sorted(data.topic.unique()))
        if len(topics) != 3 or topics in panels:
            raise ValueError("Expected distinct three-topic panels")
        panels[topics] = network.meta["network_id"]
        frames.append(data[["u", "v", "t", "topic", "sign"]])
    edges = pd.concat(frames).drop_duplicates()
    table = edges.pivot(index=["u", "v"], columns=["t", "topic"], values="sign").fillna(0)
    years = sorted(edges.t.unique())
    if len(years) != 2 or years[1] != years[0] + 1:
        raise ValueError("Expected two consecutive years")
    names = pd.Index(sorted(set(edges.u) | set(edges.v)))
    pairs = table.index.to_frame(index=False).apply(names.get_indexer)
    return table, pairs, panels, years, len(names)


def shuffle_errors(errors, strata, rng):
    # Keep the entire dyad history together, including cross-topic dependence.
    shuffled = errors.copy()
    for group in strata:
        shuffled[group] = errors[rng.permutation(group)]
    return shuffled


def run(paths, reps, seed):
    table, pairs, panels, years, n = load_panels(paths)
    signs = table.to_numpy(dtype=float)
    pooled = adjacency(pairs, signs.sum(axis=1), n)
    _, vectors = leading(pooled, 1)
    axis = np.where(vectors[:, 0] >= 0, 1, -1)
    expected = (axis[pairs.u] * axis[pairs.v])[:, None]
    errors = signs * expected
    _, membership = np.unique(signs != 0, axis=0, return_inverse=True)
    groups = [np.flatnonzero(membership == i) for i in np.unique(membership)]
    strata = [group for group in groups if len(group) > 1]

    layers = {}
    eligible = {}
    for j, key in enumerate(table.columns):
        rows = np.flatnonzero(signs[:, j])
        frame = pairs.iloc[rows]
        degree = np.bincount(np.r_[frame.u, frame.v], minlength=n)
        eligible[key] = degree >= 3
        layers[key] = (j, rows, frame, degree > 0)
    masks = {}
    for topics in panels:
        masks[topics] = np.logical_and.reduce(
            [eligible[t, topic] for t in years for topic in topics]
        )
        if masks[topics].sum() < 3:
            raise ValueError(f"Insufficient common actors for {topics}")

    def estimate(draw):
        scores = {}
        for key, (j, rows, frame, active) in layers.items():
            matrix = adjacency(frame, draw[rows, j], n)
            scores[key] = np.zeros((2, n))
            scores[key][:, active] = positions(matrix, active)
        return scores

    def measure(scores):
        return np.array(
            [
                [
                    dimensions(np.stack([scores[t, topic][:, mask] for topic in topics]))
                    for topics, mask in masks.items()
                ]
                for t in years
            ]
        )

    observed = measure(estimate(signs))
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(reps):
        simulated = expected * shuffle_errors(errors, strata, rng)
        draws.append(measure(estimate(simulated)))
    null = np.array(draws)
    # Independent checks with the same conditional noise. Under the alternative
    # each initial topic has its own axis, then all adopt the common axis.
    trials = 200
    checks = []
    for _ in range(trials):
        scores = estimate(expected * shuffle_errors(errors, strata, rng))
        unchanged = measure(scores)
        for (year, topic), layer_scores in scores.items():
            if year == years[0]:
                layer_scores *= rng.choice([-1.0, 1.0], n)
        converged = measure(scores)
        checks.append([unchanged[1] - unchanged[0], converged[1] - converged[0]])
    delta = observed[1] - observed[0]
    changes = null[:, 1] - null[:, 0]
    # Each replicate contributes one joint mean, not five independent tests.
    changes = np.concatenate([changes, changes.mean(axis=1, keepdims=True)], axis=1)
    delta = np.vstack([delta, delta.mean(axis=0)])
    checks = np.asarray(checks)
    checks = np.concatenate([checks, checks.mean(axis=2, keepdims=True)], axis=2)
    ranks = (changes[:, None, None, :, :] <= checks).sum(axis=0)
    rates = ((1 + ranks) / (reps + 1) <= 0.05).mean(axis=0)
    p = (1 + (changes <= delta).sum(axis=0)) / (reps + 1)
    adjusted = false_discovery_control(p[:-1].ravel(), method="bh").reshape(p[:-1].shape)
    rows = []
    for i, name in enumerate([*panels.values(), "joint_mean"]):
        for j, method in enumerate(("standard", "regularized")):
            sample = changes[:, i, j]
            lo, hi = np.quantile(sample, [0.025, 0.975])
            rows.append(
                {
                    "panel": name,
                    "method": method,
                    "start": years[0],
                    "end": years[1],
                    "observed_change": delta[i, j],
                    "null_mean": sample.mean(),
                    "excess": delta[i, j] - sample.mean(),
                    "null_low": lo,
                    "null_high": hi,
                    "p_drop": p[i, j],
                    "q_panels": adjusted[i, j] if i < len(panels) else np.nan,
                    "reps": reps,
                    "seed": seed,
                    "trials": trials,
                    "false_alarm": rates[0, i, j],
                    "power": rates[1, i, j],
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("networks", type=Path, nargs="+")
    parser.add_argument("--reps", type=int, default=999)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.reps < 1:
        parser.error("--reps must be positive")
    result = run(args.networks, args.reps, args.seed)
    print(result.to_csv(index=False, float_format="%.6f"), end="")

"""Worst remaining alignment gain after deleting one topic."""

import numpy as np
import pandas as pd
from scipy.linalg import hadamard

from scripts.vote_replication import axes, panels, project, supreme_court, united_nations

DESIGNS = {
    "stable": ("AAAABC", "AAAABC"),
    "rotation": ("AAABBB", "CCCDDD"),
    "single": ("AAAABC", "AAAAAC"),
    "distributed": ("AAABBB", "AAAAAB"),
}


def alignment(scores):
    """Mean squared correlation across unordered distinct pairs of layers."""
    x = np.asarray(scores, dtype=float)
    if x.ndim != 2 or len(x) < 2 or not np.isfinite(x).all():
        raise ValueError("Need at least two finite layer vectors")
    x = x - x.mean(axis=1, keepdims=True)
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    if np.any(lengths < 1e-12):
        raise ValueError("Constant axis")
    unit = x / lengths
    return np.mean((unit @ unit.T)[np.triu_indices(len(x), 1)] ** 2)


def sensitivity(before, after):
    if before.shape != after.shape or len(before) < 3:
        raise ValueError("Need matching panels with at least three layers")
    a, b = alignment(before), alignment(after)
    gains = np.array(
        [
            alignment(np.delete(after, j, axis=0)) - alignment(np.delete(before, j, axis=0))
            for j in range(len(before))
        ]
    )
    return a, b, gains


def observed():
    for name, source in [("UN", united_nations), ("SCOTUS", supreme_court)]:
        topics, layers, _ = panels(source())
        scores = np.array([[axes(x.T @ x) for x in map(project, pair)] for pair in layers])
        for k, method in enumerate(["standard", "regularized"]):
            a, b, g = sensitivity(scores[:, 0, k], scores[:, 1, k])
            yield {
                "dataset": name,
                "method": method,
                "before": a,
                "after": b,
                "gain": b - a,
                "worst": g.min(),
                "excluded": topics[g.argmin()],
            }


def simulate(rng, design, error, decisions):
    truth = hadamard(32)[1:5]
    panels = []
    for period in DESIGNS[design]:
        scores = []
        for label in period:
            group = truth[ord(label) - ord("A")]
            votes = group[:, None] * np.where(rng.random((32, decisions)) < error, -1, 1)
            x = project(votes)
            scores.append(axes(x.T @ x)[1])
        panels.append(np.array(scores))
    a, b, g = sensitivity(*panels)
    return b - a, g.min(), g.argmin()


def benchmark(reps=500):
    rng = np.random.default_rng(401)
    for error, decisions in [(0.2, 30), (0.35, 12), (0.2, 12), (0.35, 30)]:
        # Independent calibration draws. Include a real but localized change.
        critical = max(
            np.quantile(
                [simulate(rng, d, error, decisions)[1] for _ in range(reps)], 0.95, method="higher"
            )
            for d in ("stable", "rotation", "single")
        )
        for design in DESIGNS:
            delta, worst, idx = np.array(
                [simulate(rng, design, error, decisions) for _ in range(reps)]
            ).T
            yield {
                "design": design,
                "error": error,
                "decisions": decisions,
                "reps": reps,
                "median_gain": np.median(delta),
                "median_worst": np.median(worst),
                "positive": np.mean(worst > 0),
                "threshold": critical,
                "detected": np.mean(worst > critical),
                "localization": np.mean(idx == 4) if design == "single" else None,
            }


if __name__ == "__main__":
    print(pd.DataFrame(observed()).to_string(index=False))
    print(pd.DataFrame(benchmark()).to_csv(index=False, float_format="%.6f"), end="")

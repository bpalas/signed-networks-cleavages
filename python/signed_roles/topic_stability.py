"""One-to-one topic overlap on a fixed panel of documents, without edge signs."""

from collections import Counter, defaultdict
from itertools import combinations
from statistics import median

import numpy as np
from scipy.optimize import linear_sum_assignment


def matched_jaccard(
    reference: dict[str, int], other: dict[str, int]
) -> tuple[dict[int, float], dict[int, float]]:
    """Score non-noise groups in both runs. Missing matches score zero.

    Group order follows the first stable document ID, independent of label names.
    Documents assigned to noise (-1) remain in the other group's denominator.
    """
    if not reference or reference.keys() != other.keys():
        raise ValueError("Expected identical, nonempty document panels")
    if any(v < -1 for run in (reference, other) for v in run.values()):
        raise ValueError("Only -1 represents noise")
    docs = sorted(reference)
    left, right = [Counter(run[d] for d in docs if run[d] != -1) for run in (reference, other)]
    scores = dict.fromkeys(left, 0.0)
    reverse = dict.fromkeys(right, 0.0)
    if not left or not right:
        return scores, reverse
    rows = {label: i for i, label in enumerate(left)}
    cols = {label: i for i, label in enumerate(right)}
    intersections = np.zeros((len(left), len(right)), dtype=np.int64)
    for d in docs:
        a, b = reference[d], other[d]
        if a != -1 and b != -1:
            intersections[rows[a], cols[b]] += 1
    union = np.array(list(left.values()))[:, None] + list(right.values()) - intersections
    overlap = intersections / union
    labels, targets = list(left), list(right)
    for i, j in zip(*linear_sum_assignment(overlap, maximize=True)):
        scores[labels[i]] = reverse[targets[j]] = float(overlap[i, j])
    return scores, reverse


def seed_stability(runs: dict[int, dict[str, int]]) -> dict[int, dict[int, tuple[float, float]]]:
    """Return (median, minimum) per seed and group for the v1 panel."""
    if set(runs) != {7, 17, 27, 37, 47}:
        raise ValueError("Expected all five v1 seeds")
    values = {seed: defaultdict(list) for seed in runs}
    for a, b in combinations(sorted(runs), 2):
        left, right = matched_jaccard(runs[a], runs[b])
        for seed, scores in ((a, left), (b, right)):
            for group, score in scores.items():
                values[seed][group].append(score)
    return {
        seed: {group: (median(scores), min(scores)) for group, scores in groups.items()}
        for seed, groups in values.items()
    }

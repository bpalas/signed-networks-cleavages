"""Geometry of issue axes on one ordered actor panel, independent of vote encoding."""

from dataclasses import dataclass

import numpy as np


class Unidentified(ValueError):
    """The available data cannot identify a unique direction."""


@dataclass(frozen=True)
class Geometry:
    axis: np.ndarray
    concentration: float
    gap: float
    dimension: float


def unit_rows(scores):
    """Center and normalize each issue. Opposite orientations encode the same split."""
    x = np.asarray(scores, dtype=float)
    if x.ndim != 2 or not len(x) or x.shape[1] < 3 or not np.isfinite(x).all():
        raise ValueError("Expected finite issue-by-actor scores on a common panel")
    x = x - x.mean(axis=1, keepdims=True)
    lengths = np.linalg.norm(x, axis=1, keepdims=True)
    if np.any(lengths <= 1e-12):
        raise Unidentified("constant issue scores")
    return x / lengths


def geometry(scores):
    """Equal-weight projectors via a thin SVD, never a dense actor-by-actor matrix."""
    unit = unit_rows(scores)
    _, singular, axes = np.linalg.svd(unit, full_matrices=False)
    spectrum = singular**2 / len(unit)
    gap = spectrum[0] - (spectrum[1] if len(spectrum) > 1 else 0)
    if gap <= 1e-9:
        raise Unidentified("tied consensus")
    return Geometry(axes[0], spectrum[0], gap, 1.0 / (spectrum @ spectrum))


def overlap(left: Geometry, right: Geometry) -> float:
    """Direction similarity, not the proportion of people keeping a label."""
    return float((left.axis @ right.axis) ** 2)


def transfer(frozen: Geometry, target_scores) -> float:
    """Retrospective Rayleigh quotient, defined even for a tied target consensus."""
    return float(np.mean((unit_rows(target_scores) @ frozen.axis) ** 2))

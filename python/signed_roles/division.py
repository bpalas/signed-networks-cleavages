"""How strong a division is, and whether two layers share it, beyond the margins of each table."""

from dataclasses import dataclass

import numpy as np
from scipy.special import expit

from signed_roles.plant import plant

DRAWS = 39
LEVEL = 0.05
SAME = 0.5


@dataclass(frozen=True)
class Layer:
    pairs: np.ndarray  # tables by people by people, centered. The observed table goes first.
    squares: np.ndarray  # tables by people by decisions
    spread: np.ndarray  # variance of each pair over the tables

    @property
    def decisions(self):
        return self.squares.shape[2]


@dataclass(frozen=True)
class Comparison:
    product: float
    first: float  # squared strengths
    second: float
    p_first: float
    p_second: float

    @property
    def clear(self):
        return bool(max(self.p_first, self.p_second) <= LEVEL and min(self.first, self.second) > 0)

    @property
    def similarity(self):
        return self.product / np.sqrt(self.first * self.second) if self.clear else np.nan

    @property
    def verdict(self):
        if not self.clear:
            return "undetermined"
        return "same" if self.similarity >= SAME else "different"


def expected(x, steps=60):
    """Chance of a yes with one effect per person and one per decision."""
    seen = np.isfinite(x)
    y = np.nan_to_num((x + 1) / 2) * seen
    a, b = np.zeros(x.shape[0]), np.zeros(x.shape[1])
    for _ in range(steps):
        for axis in (1, 0):
            p = expit(a[:, None] + b) * seen
            var = (p * (1 - p)).sum(axis=axis)
            step = np.clip((y - p).sum(axis=axis) / np.maximum(var, 1e-3), -1, 1)
            if axis:
                a = np.clip(a + step, -9, 9)
            else:
                b = np.clip(b + step, -9, 9)
    return expit(a[:, None] + b) * seen


def block(x, rng, draws=DRAWS, sweeps=6, *, legacy=False):
    """The observed table and others with its margins.

    Conditional on a shared intermediate table, the observed and simulated
    tables have the same law under the uniform null. Independent draws from
    this hub keep the indices exchangeable when several blocks are summed.
    The old serial path is retained only to reproduce the original study.
    """
    x = x[:, (x == 1).any(axis=0) & (x == -1).any(axis=0)]
    if x.shape[1] < 2:
        return []
    flat = np.ones(x.shape[::-1])
    tables = [x]
    if legacy:
        before = int(rng.integers(draws + 1))
        for length in (before, draws - before):
            y = x
            for _ in range(length):
                y = plant(y, flat, 0.0, rng, sweeps)
                tables.append(y)
    else:
        # At theta=0 the transition is reversible. Use the same number of
        # sweeps to reach the hub and to generate each independent branch.
        hub = plant(x, flat, 0.0, rng, sweeps)
        tables.extend(plant(hub, flat, 0.0, rng, sweeps) for _ in range(draws))
    p, seen = expected(x), np.isfinite(x)
    r = np.where(seen, (np.nan_to_num(np.array(tables)) + 1) / 2 - p, 0)
    return [(np.einsum("die,dje->dij", r, r), r**2)]


def layer(blocks):
    """Add tables of several topics or periods. Each one keeps its own margins."""
    if not blocks:
        return None
    pairs = sum(b[0] for b in blocks)
    pairs = pairs - pairs.mean(axis=0)
    squares = np.concatenate([b[1] for b in blocks], axis=2)
    return Layer(pairs, squares, pairs.var(axis=0, ddof=1))


def strength(a, w):
    """Agreement between different decisions, minus its mean without a division, and its p."""
    whole = ((a.pairs * w) ** 2).sum(axis=(1, 2))
    own = np.einsum("die,die->d", np.einsum("ij,dje->die", w**2, a.squares), a.squares)
    value = whole - own
    slack = 1e-9 * np.abs(value).max()
    m = a.decisions
    return (value[0] - value[1:].mean()) * m / (m - 1), (value >= value[0] - slack).mean()


def compare(a, b):
    """Both layers under one weight per pair, larger where both tables can move."""
    nothing = Comparison(np.nan, 0.0, 0.0, 1.0, 1.0)
    if a is None or b is None:
        return nothing
    ok = (np.minimum(a.spread, b.spread) > 0.02) & ~np.eye(len(a.spread), dtype=bool)
    if ok.sum() < 6:
        return nothing
    va, vb = np.where(ok, a.spread, 1), np.where(ok, b.spread, 1)
    w = np.where(ok, 1 / (1 / va + 1 / vb), 0)
    w = np.sqrt(w / w.sum())
    wa, wb = w / va, w / vb
    (first, p_first), (second, p_second) = strength(a, wa), strength(b, wb)
    product = float((a.pairs[0] * wa * b.pairs[0] * wb).sum())
    return Comparison(product, first, second, p_first, p_second)

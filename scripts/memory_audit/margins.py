"""Conditional sign tests and exact mobility with fixed topology and signed degrees."""

from collections import defaultdict
from itertools import combinations

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

from . import ba


def squares(i, j):
    """Two paths with equal endpoints form a square, counted once per diagonal."""
    incident = defaultdict(list)
    for k, (u, v) in enumerate(zip(i, j, strict=True)):
        incident[u].append((v, k))
        incident[v].append((u, k))
    opposite = defaultdict(list)
    for neighbors in incident.values():
        for (u, a), (v, b) in combinations(sorted(neighbors), 2):
            opposite[u, v].append((a, b))
    return [
        (a, b, d, c) for paths in opposite.values() for (a, b), (c, d) in combinations(paths, 2)
    ]


def conditional(i, j, y, pred, seed, sweeps, positions=2000):
    """Randomize the observed position on a reversible trajectory and count ties."""
    rng = np.random.default_rng(seed)
    obs = rng.integers(positions)
    cycles = squares(i, j)
    changed = set()
    states = [ba(pred, y)]
    degree = np.bincount(np.r_[i, j], np.tile(y, 2))
    if cycles:
        for length in (obs, positions - 1 - obs):
            signs = y.astype(int).tolist()
            for _ in range(length):
                proposals = rng.integers(len(cycles), size=sweeps * len(i))
                for idx in proposals.tolist():
                    a, b, c, d = cycles[idx]
                    if signs[a] == signs[c] and signs[b] == signs[d] and signs[a] != signs[b]:
                        signs[a], signs[b], signs[c], signs[d] = (
                            signs[b],
                            signs[a],
                            signs[d],
                            signs[c],
                        )
                        changed.update((a, b, c, d))
                states.append(ba(pred, np.array(signs)))
            np.testing.assert_array_equal(np.bincount(np.r_[i, j], np.tile(signs, 2)), degree)
    return {
        "sweeps": sweeps,
        "cycles": len(cycles) // 2,
        "moved": len(changed),
        "n_states": len(states),
        "levels": len(np.unique(np.round(states, 10))),
        "null_mean": np.mean(states[1:]) if cycles else states[0],
        "p": np.mean(np.asarray(states) >= states[0] - 1e-12) if np.isfinite(states[0]) else 1.0,
    }


def movable(i, j, y):
    """Union of all feasible flip sets, including those unreachable by square moves."""
    n = len(i)
    _, ids = np.unique(np.r_[i, j], return_inverse=True)
    # For every actor the signed sum over flipped incidences must be zero.
    mat = coo_matrix((np.tile(y.astype(float), 2), (ids, np.tile(np.arange(n), 2)))).tocsc()
    seen = np.zeros(n, bool)
    while not seen.all():
        res = milp(
            -(~seen).astype(float),
            integrality=np.ones(n),
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(mat, 0, 0),
            options={"mip_rel_gap": 0.0},
        )
        if not res.success or (mat @ (res.x > 0.5)).any():
            raise RuntimeError("Failed to certify fixed-margin mobility")
        flip = res.x > 0.5
        if not (flip & ~seen).any():
            break
        seen |= flip
    return seen


def exact(i, j, y, pred, mask):
    """Enumerate all feasible assignments on the movable edges if at most 20."""
    n = int(mask.sum())
    if n > 20:
        return {}
    _, nodes = np.unique(np.r_[i[mask], j[mask]], return_inverse=True)
    incidence = np.zeros((n, len(np.unique(nodes))), dtype=int)
    incidence[np.tile(np.arange(n), 2), nodes] = 1
    size = 1 << n
    total = upper = 0
    for start in range(0, size, 8192):
        flip = (np.arange(start, min(start + 8192, size))[:, None] >> np.arange(n)) & 1
        removed = flip * y[mask]
        valid = removed[(removed @ incidence == 0).all(axis=1)]
        # With both sign counts held fixed, hits and balanced accuracy order alike.
        total += len(valid)
        upper += (valid @ pred[mask] <= 0).sum()
    return {"configurations": total, "exact_p": upper / total}

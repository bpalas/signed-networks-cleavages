"""Votes with a known division, on the participation and margins of a real table."""

import numpy as np


def plant(votes, camps, theta, rng, sweeps=40):
    """Sample a table with probability proportional to prod_e cosh(theta / 4 * sum_i u_ei x_ie).

    votes: people by decisions, with 1, -1 or nan. camps: decisions by people, with 1 or -1.
    Participation, the total of every person and the split of every decision stay fixed. Free of
    margins, theta is the gap between the camps in logits. Zero makes every table equally likely.
    """
    x = np.array(votes, dtype=float)
    m = x.shape[1]
    if m < 2:
        return x
    field = theta / 4 * np.asarray(camps, dtype=float).T
    seen = np.nan_to_num(x)
    for _ in range(sweeps):
        # The direction of each decision given its votes, then swaps given the directions.
        lean = 2 * np.einsum("ie,ie->e", field, seen)
        push = field * np.where(rng.random(m) < 1 / (1 + np.exp(-np.clip(lean, -500, 500))), 1, -1)
        for a, b in zip(rng.integers(m, size=m), rng.integers(1, m, size=m), strict=True):
            b = (a + b) % m
            rows = np.flatnonzero(seen[:, a] * seen[:, b] == -1)
            rows = rng.permutation(rows)[: len(rows) // 2 * 2]
            i, j = rows[::2], rows[1::2]
            differ = seen[i, a] != seen[j, a]
            i, j = i[differ], j[differ]
            # Heat bath on who of the two votes yes in a, with the opposite votes in b.
            gain = push[:, a] - push[:, b]
            first = rng.random(len(i)) < 1 / (1 + np.exp(-2 * (gain[i] - gain[j])))
            value = np.where(first, 1.0, -1.0)
            seen[i, a], seen[j, a] = value, -value
            seen[i, b], seen[j, b] = -value, value
    return np.where(np.isfinite(x), seen, np.nan)

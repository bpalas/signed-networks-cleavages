"""Finite multiplex recovery under continuous layer alignment."""

from itertools import product

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

HORIZONS = (0, 1, 3)
RHO = 0.8


def signs(rng, size, mean):
    return np.where(rng.random(size) < (1 - mean) / 2, -1.0, 1.0)


def edges(rng, n, d):
    # Sample distinct upper-triangle entries without allocating the triangle.
    ids = rng.choice(n * (n - 1) // 2, n * d // 2, replace=False)
    j = ((1 + np.sqrt(1 + 8 * ids)) / 2).astype(int)
    return ids - j * (j - 1) // 2, j


def fit(n, layers):
    i, j, y = (np.concatenate(items) for items in zip(*layers, strict=True))
    a = coo_matrix((y, (i, j)), shape=(n, n)).tocsr()
    a = a + a.T
    degree = np.asarray(abs(a).sum(axis=1)).ravel()
    if not degree.any():
        return np.zeros(n)
    s = (degree + degree.mean()) ** (-0.5)
    b = a.multiply(s[:, None]).multiply(s).tocsr()
    values, vectors = eigsh(
        b, k=2, which="LA", tol=1e-9, v0=np.random.default_rng(91).normal(size=n)
    )
    if values[-1] - values[-2] < 1e-9:
        return np.zeros(n)
    x = vectors[:, -1]
    return np.where(abs(x) < 1e-9, 0, np.sign(x))


def overlap(z, truth):
    n = len(truth)
    return ((z @ truth) ** 2 - (z * z).sum()) / (n * (n - 1))


def expectation(q, error, rho, h, recovery):
    return 0.5 + 0.5 * (1 - 2 * error) * q**2 * rho ** (2 * h) * recovery


def replicate(n, d, error, q, rep):
    rng = np.random.default_rng([7193, n, d, rep])
    truth = signs(rng, n, 0)

    def layer(state):
        local = state * signs(rng, n, q)
        i, j = edges(rng, n, d)
        return local, (i, j, local[i] * local[j] * signs(rng, len(i), 1 - 2 * error))

    train = [layer(truth) for _ in range(3)]
    z = fit(n, [v for _, v in train])
    recovery = overlap(z, truth)
    forecasts = np.array([z, truth, train[0][0]])
    state = truth
    for h in range(max(HORIZONS) + 1):
        if h:
            state = state * signs(rng, n, RHO)
        if h not in HORIZONS:
            continue
        scores = []
        for _ in range(2):
            _, (i, j, y) = layer(state)
            scores.append(0.5 + 0.5 * (forecasts[:, i] * forecasts[:, j] * y).mean(axis=1))
        estimate, oracle, copy = np.mean(scores, axis=0)
        expected = expectation(q, error, RHO, h, recovery)
        yield {
            "h": h,
            "recovery": recovery,
            "coverage": np.mean(z != 0),
            "estimate": estimate,
            "expected": expected,
            "residual": estimate - expected,
            "oracle": oracle,
            "copy": copy,
            "minimum": min(s[0] for s in scores),
        }


def summarize(args):
    n, d, error, q, reps = args
    frame = pd.DataFrame(row for rep in range(reps) for row in replicate(n, d, error, q, rep))
    rows = []
    for h, group in frame.groupby("h"):
        g = group.drop(columns="h")
        rows.append(
            {
                "n": n,
                "d": d,
                "error": error,
                "q": q,
                "h": h,
                "reps": reps,
                **g.mean().to_dict(),
                **g.sem().add_suffix("_se").to_dict(),
                "oracle_theory": expectation(q, error, RHO, h, 1),
                "copy_theory": expectation(q, error, RHO, h, q * q),
            }
        )
    return rows


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    cases = product((128, 512), (2, 6), (0.1, 0.25), [i / 10 for i in range(11)], (100,))
    with ProcessPoolExecutor(max_workers=2) as pool:
        out = pd.DataFrame(row for batch in pool.map(summarize, cases) for row in batch)
    print(out.to_csv(index=False, float_format="%.8f"), end="")

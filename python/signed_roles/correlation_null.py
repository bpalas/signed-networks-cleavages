"""Factor-model nulls for signed correlation networks.

A signed correlation network can show an antagonism axis that the data do not
contain: removing the market mode from groups that only co-move positively
leaves negative residual correlations between the groups. The nonnegative null
keeps the groups (factors with nonnegative loadings) and drops any genuine
opposition; the free-sign null keeps both and serves as a calibration check.
"""

from __future__ import annotations

import numpy as np

MIN_UNIQUE = 0.02


def marchenko_pastur_factors(corr: np.ndarray, n_obs: int) -> int:
    """Number of eigenvalues above the Marchenko-Pastur upper edge."""
    n = corr.shape[0]
    edge = (1 + np.sqrt(n / n_obs)) ** 2
    return max(1, int((np.linalg.eigvalsh(corr) > edge).sum()))


def free_sign_loadings(corr: np.ndarray, k: int) -> np.ndarray:
    vals, vecs = np.linalg.eigh(corr)
    order = np.argsort(vals)[::-1][:k]
    return vecs[:, order] * np.sqrt(np.clip(vals[order], 0, None))


def nonnegative_loadings(corr: np.ndarray, k: int, iters: int = 3000, tol: float = 1e-9) -> np.ndarray:
    """Symmetric NMF of the positive part of the off-diagonal correlations.

    Multiplicative updates of Ding et al. (2005) [verificar]; the diagonal is
    re-imputed from the current fit so that it does not drive the loadings.
    """
    target = np.clip(corr, 0, None)
    w = np.abs(free_sign_loadings(corr, k)) + 1e-3
    previous = np.inf
    for _ in range(iters):
        fit = w @ w.T
        np.fill_diagonal(target, np.diag(fit))
        w *= 0.5 + 0.5 * (target @ w) / np.maximum(fit @ w, 1e-12)
        loss = np.linalg.norm(np.triu(target - w @ w.T, 1))
        if previous - loss < tol * max(previous, 1.0):
            break
        previous = loss
    return w


def factor_covariance(loadings: np.ndarray) -> np.ndarray:
    common = loadings @ loadings.T
    unique = np.clip(1 - np.diag(common), MIN_UNIQUE, None)
    cov = common + np.diag(unique)
    scale = 1 / np.sqrt(np.diag(cov))
    return cov * np.outer(scale, scale)


def simulate_returns(cov: np.ndarray, n_obs: int, rng: np.random.Generator) -> np.ndarray:
    return rng.multivariate_normal(np.zeros(cov.shape[0]), cov, size=n_obs, method="cholesky")

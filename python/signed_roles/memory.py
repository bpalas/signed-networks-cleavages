"""Matched tests of historical camp information, conditional on observing a sign."""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.special import expit

PAIR = ["i", "j"]
LOCAL = ["small_degree", "large_degree", "low_rate", "high_rate", "concordant", "discordant"]


def new_pairs(past, target, n):
    """Use raw incidence, including ties, held layers and off-panel intermediaries."""
    x = csr_matrix((np.ones(len(past)), (past.i, past.j)), shape=(n, n))
    x = (x + x.T).astype(bool)
    if target.empty:
        return target.assign(remote=False)
    i, j = target.i.to_numpy(), target.j.to_numpy()
    keep = ~np.asarray(x[i, j]).ravel()
    shared = x[i[keep]].multiply(x[j[keep]]).getnnz(axis=1)
    return target[keep].assign(remote=shared == 0)


def extend(panel, graph):
    """One synchronous signed majority from the fitted core. Ties abstain."""
    seed = np.zeros(graph.shape[0])
    seed[panel.index] = panel.z
    out = np.sign(graph @ seed)
    out[panel.index] = seed[panel.index]
    return pd.DataFrame({"z": out}).loc[out != 0]


def features(test, panel, g):
    """Symmetric pair covariates from training only. Zero local evidence is explicit."""
    sample = test[test.i.isin(panel.index) & test.j.isin(panel.index)].copy()
    a, b = sample.i.to_numpy(), sample.j.to_numpy()
    degree = g.getnnz(axis=1)
    rate = ((g > 0).getnnz(axis=1) + 1) / (degree + 2)
    sample["small_degree"] = np.log1p(np.minimum(degree[a], degree[b]))
    sample["large_degree"] = np.log1p(np.maximum(degree[a], degree[b]))
    sample["low_rate"] = np.minimum(rate[a], rate[b])
    sample["high_rate"] = np.maximum(rate[a], rate[b])
    shared = g[a].multiply(g[b])
    sample["concordant"] = np.log1p((shared > 0).getnnz(axis=1))
    sample["discordant"] = np.log1p((shared < 0).getnnz(axis=1))
    # A length-three walk between distinct nonadjacent endpoints is a simple path.
    # Compute only the rows needed, once per distinct first endpoint.
    unique, index = np.unique(a, return_inverse=True)
    two = g[unique] @ g
    sample["path3"] = np.arcsinh(two[index].multiply(g[b]).sum(axis=1).A1)
    sample["axis"] = panel.z.loc[a].to_numpy() * panel.z.loc[b].to_numpy()
    return sample


def add_labels(sample, labels):
    """Use identical complete cases for both nested models, never group unknowns."""
    out = sample.copy()
    for key in labels:
        left, right = out.i.map(labels[key]), out.j.map(labels[key])
        out[key] = (left == right).astype(float).where(left.notna() & right.notna())
    return out.dropna(subset=list(labels))


@dataclass
class Forecast:
    columns: list[str]
    center: np.ndarray
    scale: np.ndarray
    coef: np.ndarray

    def probability(self, sample):
        x = (sample[self.columns].to_numpy(float) - self.center) / self.scale
        return expit(self.coef[0] + x @ self.coef[1:])


def calibrate(sample, columns):
    """Ridge logistic model, one fixed unit penalty, unpenalized intercept."""
    x = sample[columns].to_numpy(float)
    y = (sample.sign.to_numpy() > 0).astype(float)
    if len(np.unique(y)) < 2:
        raise ValueError("Two calibration signs required")
    center, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-10] = 1
    x = np.column_stack([np.ones(len(x)), (x - center) / scale])

    def objective(w):
        logits = x @ w
        penalty = w.copy()
        penalty[0] = 0
        loss = np.sum(np.logaddexp(0, logits) - y * logits) + 0.5 * (penalty @ penalty)
        return loss, x.T @ (expit(logits) - y) + penalty

    result = minimize(objective, np.zeros(x.shape[1]), method="L-BFGS-B", jac=True)
    if not result.success:
        raise RuntimeError(result.message)
    return Forecast(columns, center, scale, result.x)


def paired_gain(sample, base, augmented, seed, reps=2000):
    """Paired reduction in Brier loss. Actor weights vary only the test population."""
    y = (sample.sign.to_numpy() > 0).astype(float)
    loss0, loss1 = (y - base) ** 2, (y - augmented) ** 2
    delta = loss0 - loss1
    ids, inverse = np.unique(sample[PAIR].to_numpy().ravel(), return_inverse=True)
    i, j = inverse.reshape(-1, 2).T
    rng = np.random.default_rng(seed)
    draws = []
    for start in range(0, reps, 100):
        weights = rng.exponential(size=(min(100, reps - start), len(ids)))
        w = weights[:, i] * weights[:, j]
        draws.extend((w @ delta) / w.sum(axis=1))
    low, high = np.quantile(draws, [0.025, 0.975])
    return {
        "brier_base": loss0.mean(),
        "brier_plus_axis": loss1.mean(),
        "gain": delta.mean(),
        "low": low,
        "high": high,
    }

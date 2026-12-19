"""Transfer signed partitions across BrainSpace discovery and validation groups."""

import numpy as np
import pandas as pd
from signed_roles.builders.extra import remove_global_mode, top_edges
from signed_roles.correlation_null import (
    factor_covariance,
    marchenko_pastur_factors,
    nonnegative_loadings,
)
from signed_roles.sources import fetch

REVISION = "6ee275075f889135b7ad01379f255640d0d398b0"
ROOT = (
    f"https://raw.githubusercontent.com/MICA-MNI/BrainSpace/{REVISION}/brainspace/datasets/matrices"
)


def load(group, atlas, size):
    name = f"{atlas}_{size}"
    path = fetch(
        f"{ROOT}/{group}_group/{name}_mean_connectivity_matrix.csv",
        "brain_replication",
        f"{group}_{name}.csv",
        "BrainSpace group connectivity, Vos de Wael et al. (2018)",
    )
    matrix = np.loadtxt(path, delimiter=",")
    assert matrix.shape == (size, size) and np.allclose(matrix, matrix.T)
    np.fill_diagonal(matrix, 1.0)
    return matrix


def sides(residual):
    return np.where(np.linalg.eigh(residual)[1][:, -1] >= 0, 1, -1)


def accuracy(axis, edges):
    predicted = axis[edges.u] * axis[edges.v]
    rates = (predicted == edges.sign).groupby(edges.sign).mean()
    return rates.mean() if len(rates) == 2 else np.nan


def experiment(atlas, size):
    main = load("main", atlas, size)
    holdout = load("holdout", atlas, size)
    # Match the effective sample size convention from build_extra.py.
    clipped = np.maximum(main, 0)
    rank = marchenko_pastur_factors(clipped, 1200)
    positive = factor_covariance(nonnegative_loadings(clipped, rank))
    axis = sides(remove_global_mode(main))
    control = sides(remove_global_mode(positive))
    validation = remove_global_mode(holdout)
    # Random relabeling keeps both group sizes and the validation graph fixed.
    rng = np.random.default_rng(42)
    shuffled = np.array([rng.permutation(axis) for _ in range(999)])
    for density in (0.05, 0.10, 0.20):
        edges = top_edges(validation, density)
        raw = top_edges(holdout, density)
        score = accuracy(axis, edges)
        null_scores = []
        for sign, group in edges.groupby("sign"):
            matched = shuffled[:, group.u] * shuffled[:, group.v] == sign
            null_scores.append(matched.mean(axis=1))
        null = np.mean(null_scores, axis=0)
        yield {
            "atlas": atlas,
            "size": size,
            "density": density,
            "rank": rank,
            "raw_negative": (raw.sign < 0).mean(),
            "residual_negative": (edges.sign < 0).mean(),
            "transfer": score,
            "shuffle_mean": null.mean(),
            "shuffle_p": (1 + np.sum(null >= score)) / (1 + len(null))
            if np.isfinite(score)
            else np.nan,
            "nonnegative_fit": accuracy(control, edges),
            "agreement": (1 + abs(np.mean(axis * control))) / 2,
        }


if __name__ == "__main__":
    rows = []
    for atlas in ("schaefer", "vosdewael"):
        for size in (100, 200, 300, 400):
            rows.extend(experiment(atlas, size))
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.5f"), end="")

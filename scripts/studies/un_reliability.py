"""Exploratory G4. Forecast the weaker gain across two held-out UN issues."""

import numpy as np
import pandas as pd

ORIGINS = (1999, 2004, 2009, 2014)
BASE = ["disagreement", "activity", "coverage", "small_share"]
MODELS = {
    "mean": [],
    "base": BASE,
    "concentration": [*BASE, "concentration"],
    "memory": [*BASE, "memory"],
    "both": [*BASE, "concentration", "memory"],
}


def _predict(train, test, features, weights):
    """Minimize origin-balanced mean squared error plus 0.1 times squared slope norm."""
    y = train.min_gain.to_numpy(dtype=float)
    intercept = weights @ y
    x = train[features].to_numpy(dtype=float)
    center = weights @ x
    x = x - center
    scale = np.sqrt(weights @ (x**2))
    keep = scale > 1e-12
    if not keep.any():
        return np.full(len(test), intercept)
    z = x[:, keep] / scale[keep]
    rhs = z.T @ (weights * (y - intercept))
    coef = np.linalg.solve(z.T @ (weights[:, None] * z) + 0.1 * np.eye(z.shape[1]), rhs)
    new = (test[features].to_numpy(dtype=float) - center)[:, keep] / scale[keep]
    return intercept + new @ coef


def reliability(pairs):
    """One row per forecast origin, using only outcomes known by that cut.

    Each row describes a five-year forecast. Its outcome is known exactly at
    the next cut. Every model uses the same complete train and test rows.
    """
    if not pairs.origin.isin(ORIGINS).all():
        raise ValueError("Unexpected origin")
    if "test_end" in pairs and not pairs.test_end.eq(pairs.origin + 5).fillna(False).all():
        raise ValueError("Expected five-year outcomes")
    if pairs[["first", "second"]].isna().any().any() or pairs["first"].eq(pairs["second"]).any():
        raise ValueError("Expected two distinct issues")
    keys = {
        (t, frozenset((a, b))) for t, a, b in zip(pairs.origin, pairs["first"], pairs["second"])
    }
    if len(keys) != len(pairs):
        raise ValueError("Duplicate issue pair at one origin")

    values = pairs[[*MODELS["both"], "min_gain"]].to_numpy(dtype=float, na_value=np.nan)
    common = pairs[np.isfinite(values).all(axis=1)]
    records = []
    for origin in ORIGINS[1:]:
        train = common[common.origin < origin]
        test = common[common.origin == origin]
        row = {
            "origin": origin,
            "train_origins": train.origin.nunique(),
            "train_pairs": len(train),
            "test_pairs": len(test),
            "status": "ok",
            **{f"mse_{name}": np.nan for name in MODELS},
        }
        records.append(row)
        if train.empty or test.empty:
            row["status"] = "no training rows" if train.empty else "no test rows"
            continue
        weights = 1 / train.groupby("origin").origin.transform("size").to_numpy()
        weights /= weights.sum()
        for name, features in MODELS.items():
            pred = _predict(train, test, features, weights)
            row[f"mse_{name}"] = np.mean((test.min_gain.to_numpy(dtype=float) - pred) ** 2)
    return pd.DataFrame(records)

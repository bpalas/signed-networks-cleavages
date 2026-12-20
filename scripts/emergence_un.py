"""Descriptive time decay of cross-topic pair covariance on fixed support."""

import numpy as np
import pandas as pd

from scripts.un_transfer import blocks
from scripts.vote_replication import united_nations


def covariance(x):
    # x[period, topic, pair]. Pair coordinates are dependent in observed votes.
    centered = x - x.mean(axis=2, keepdims=True)
    cross = centered[0] @ centered.transpose(0, 2, 1) / (x.shape[2] - 1)
    return cross[:, ~np.eye(x.shape[1], dtype=bool)].mean(axis=1)


def trajectories(data):
    years = sorted({year for year, _ in data})
    topics = sorted({topic for _, topic in data})
    actors = sorted(set.intersection(*(set(x.index) for x in data.values())))
    i, j = np.triu_indices(len(actors), 1)
    values = []
    counts = []
    for year in years:
        for topic in topics:
            v = data[year, topic].reindex(actors).to_numpy(float)
            mask = np.isfinite(v).astype(float)
            v = np.nan_to_num(v)
            values.append((v @ v.T)[i, j])
            counts.append((mask @ mask.T)[i, j])
    for minimum in (1, 3):
        keep = np.min(counts, axis=0) >= minimum
        if keep.sum() < 2:
            raise ValueError("Insufficient common pairs")
        x = np.array(values)[:, keep] / np.array(counts)[:, keep]
        panel = x.reshape(len(years), len(topics), -1)
        c = covariance(panel)
        within = np.array([covariance(period[None])[0] for period in panel])
        if np.any(within <= 0):
            raise ValueError("Non-positive within-period covariance")
        normalized = c / np.sqrt(within[0] * within)
        if c[0] <= 0:
            raise ValueError("Cannot calibrate positive signal")
        ratio = np.clip(c[1] / c[0], 0, 1)
        for h, year in enumerate(years):
            yield {
                "minimum": minimum,
                "pairs": keep.sum(),
                "countries": len(np.unique(np.r_[i[keep], j[keep]])),
                "year": year,
                "h": h,
                "observed": c[h],
                "within": within[h],
                "normalized": normalized[h],
                "ratio": ratio,
                "forecast": c[0] * ratio**h,
                "flat": c[1],
            }


if __name__ == "__main__":
    data = blocks(united_nations(1995, 2019, whole=True))
    print(pd.DataFrame(trajectories(data)).to_csv(index=False, float_format="%.8f"), end="")

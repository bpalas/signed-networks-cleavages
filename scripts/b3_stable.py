"""Paired stable-axis calibration for the two-window Chile estimator."""

import argparse

import numpy as np
import pandas as pd

from scripts import chile_v5 as chile
from scripts.axis_continuity import compare

SCENARIOS = {
    "dense": (1200, 0.15),
    "sparse": (600, 0.15),
    "noisy": (1200, 0.30),
    "sparse_noisy": (600, 0.30),
}


def sample(rng, truth):
    """Reserve the same two disjoint test sets across all fits of this window."""
    u, v = np.triu_indices(len(truth), 1)
    idx = rng.choice(len(u), 2100, replace=False)
    i, j = u[idx], v[idx]
    flips = rng.random(len(idx))
    sign = truth[i] * truth[j]

    def frame(lo, hi, error):
        y = sign[lo:hi] * np.where(flips[lo:hi] < error, -1, 1)
        return pd.DataFrame({"i": i[lo:hi], "j": j[lo:hi], "sign": y})

    held = {"B": frame(1200, 1800, 0.15), "C": frame(1800, 2100, 0.15)}
    return frame, held


def replicate(seed):
    rng = np.random.default_rng(seed)
    truth = rng.permutation(np.tile([-1, 1], 80))
    before, held0 = sample(rng, truth)
    after, held1 = sample(rng, truth)
    initial = chile.fit(before(0, 1200, 0.15)).z
    for scenario, (size, error) in SCENARIOS.items():
        current = chile.fit(after(0, size, error)).z
        # No permutation inference here. Only the paired scores of compare are used.
        for row in compare((initial, held0), (current, held1), draws=1):
            yield {
                "scenario": scenario,
                "layer": row["layer"],
                "common": row["n"],
                "switch_pct": 100 * (1 - row["agreement"]),
                "gain_pp": 100 * row["gain"],
                "forward_pp": 100 * (row["local1"] - row["cross1"]),
                "reverse_pp": 100 * (row["local0"] - row["cross0"]),
                "positive": row["pos1"],
                "negative": row["neg1"],
            }


def summarize(reps):
    records = pd.DataFrame(r for seed in range(reps) for r in replicate(271828 + seed))
    return records.groupby(["scenario", "layer"]).agg(
        runs=("gain_pp", "size"),
        valid=("gain_pp", "count"),
        mean_common=("common", "mean"),
        mean_positive=("positive", "mean"),
        mean_negative=("negative", "mean"),
        mean_switch_pct=("switch_pct", "mean"),
        p95_switch_pct=("switch_pct", lambda s: s.quantile(0.95)),
        mean_gain_pp=("gain_pp", "mean"),
        p95_gain_pp=("gain_pp", lambda s: s.quantile(0.95)),
        mean_reverse_pp=("reverse_pp", "mean"),
        p95_reverse_pp=("reverse_pp", lambda s: s.quantile(0.95)),
        mean_forward_pp=("forward_pp", "mean"),
        p95_forward_pp=("forward_pp", lambda s: s.quantile(0.95)),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reps", type=int, default=2000)
    print(summarize(parser.parse_args().reps).to_csv(float_format="%.4f"), end="")

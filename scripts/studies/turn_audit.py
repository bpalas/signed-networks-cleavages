"""Post hoc overlap audit of the 100 published SCOTUS turn simulations.

Each simulated ballot is scored twice. Only the null schedule and screening
change. The historical generator, including its period boundaries and global
13-justice allocation, is deliberately identical in the two arms.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.studies import transfer_calibration as cal

STRENGTH = 2.511289  # as printed in docs/studies/calibration/scotus.csv
SEEDS = range(22000, 22100)


def planted_overlap(source, camps):
    """Centered squared cosine of origin and future camps on each nine-justice panel."""
    result = {}
    for _, _, origin, finish in source.windows:
        panels = {tuple(panel) for end, _, panel, _, _ in source.plan if end == origin}
        if len(panels) != 1:
            raise ValueError("Overlap audit requires one fixed panel per origin")
        panel = np.array(next(iter(panels)))
        idx = cal.period_index(source.windows, [origin, finish], legacy=True)
        u, v = camps[np.ix_(idx, panel)]
        u, v = u - u.mean(), v - v.mean()
        scale = (u @ u) * (v @ v)
        if not scale:
            raise ValueError("Undefined overlap for constant camps")
        result[origin] = (u @ v) ** 2 / scale
    return result


def audit(source, seeds=SEEDS):
    for seed in seeds:
        votes, _, camps = cal.simulate_votes(
            source, "turn", STRENGTH, np.random.default_rng(seed), legacy=True, return_camps=True
        )
        overlaps = planted_overlap(source, camps)
        for legacy in (True, False):
            frame = cal.assess(
                source, votes, seed + 1, screen=60 if legacy else None, legacy=legacy
            )
            method = "legacy" if legacy else "reversed_full"
            for end, g in frame.groupby("origin"):
                yield method, "origin", overlaps[end], len(g), int(g.passes.sum())
            yield method, "family", max(overlaps.values()), len(frame), int(frame.passes.sum())


def summarize(rows):
    """Families are stratified by maximum overlap. The two origins are not independent."""
    frame = pd.DataFrame(rows, columns=["method", "unit", "overlap", "pairs", "passed_pairs"])
    records = []
    for (method, unit), g in frame.groupby(["method", "unit"], sort=False):
        low = g.overlap <= 0.05 + 1e-12
        middle = g.overlap <= 0.25 + 1e-12
        groups = {
            "all": g,
            "le_005": g[low],
            "gt_005_le_025": g[~low & middle],
            "gt_025": g[~middle],
        }
        for band, subset in groups.items():
            records.append(
                {
                    "method": method,
                    "unit": unit,
                    "band": band,
                    "n": len(subset),
                    "declared": int(subset.passed_pairs.gt(0).sum()),
                    "pairs": int(subset.pairs.sum()),
                    "passed_pairs": int(subset.passed_pairs.sum()),
                }
            )
    return pd.DataFrame(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    table = summarize(audit(cal.load("scotus")))
    args.output.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output / "scotus.csv", index=False)
    print(table.to_string(index=False))

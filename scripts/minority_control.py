"""Vary group size and proposal orientation at fixed within/between error."""

import numpy as np
import pandas as pd

from scripts.margin_transfer import predict
from scripts.un_transfer import sensitivities


def simulate(size, seed, alternate):
    rng = np.random.default_rng(seed)
    z = np.ones(100)
    z[rng.permutation(100)[:size]] = -1
    signs = np.ones(30)
    if alternate:
        signs[::2] = -1
    flips = np.where(rng.random((6, 100, 30)) < 0.1, -1.0, 1.0)
    votes = flips * z[None, :, None] * signs
    axis = predict(votes[:5])
    # Give the propensity benchmark the true size of the smaller group.
    freq = votes[:5].mean(axis=(0, 2))
    baseline = np.ones(len(z))
    baseline[np.argsort(freq + rng.random(len(z)) * 1e-9)[:size]] = -1
    same, diff, _ = sensitivities(np.stack([axis, baseline, z]), votes[5])
    transfer, rate, oracle = ((same + diff) / 2).mean(axis=1)
    return transfer, rate, oracle, abs(axis @ z) / len(z), min((axis > 0).sum(), (axis < 0).sum())


def experiment(reps=100):
    for size in [1, 5, 10, 20, 33, 50]:
        for alternate in [False, True]:
            samples = np.array([simulate(size, 8160 + i, alternate) for i in range(reps)])
            gain = samples[:, 0] - samples[:, 1]
            names = ["transfer", "yes_rate", "oracle", "overlap", "estimated_minority"]
            yield {
                "minority": size,
                "alternate": alternate,
                "reps": reps,
                **dict(zip(names, samples.mean(axis=0), strict=True)),
                "gain": gain.mean(),
                "gain_se": gain.std(ddof=1) / np.sqrt(reps),
            }


if __name__ == "__main__":
    print(pd.DataFrame(experiment()).to_csv(index=False, float_format="%.6f"), end="")

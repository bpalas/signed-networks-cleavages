"""Exact planning benchmark for B2 under independent, balanced binary trials."""

from pathlib import Path

import yaml
from scipy.stats import binom


def joint_power(n, alpha, gain):
    """Both topics must pass the first Holm cutoff, with equal independent samples."""
    critical = int(binom.isf(alpha, n, 0.5)) + 1
    one = binom.sf(critical - 1, n, 0.5 + gain)
    return critical, float(one**2)


if __name__ == "__main__":
    config = Path(__file__).resolve().parents[1] / "configs/experiments/chile_b2_v1.yaml"
    plan = yaml.safe_load(config.read_text())
    alpha = plan["alpha"] / len(plan["family"])
    print("pairs_per_topic,critical_successes,power_3pp,power_5pp,power_7pp")
    for n in (60, 200, 500, 1000, 1500, 2000):
        target = plan["target_gain_pp"]
        results = [joint_power(n, alpha, pp / 100) for pp in (target - 2, target, target + 2)]
        print(n, results[0][0], *(f"{power:.4f}" for _, power in results), sep=",")

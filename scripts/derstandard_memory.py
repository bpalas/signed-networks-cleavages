"""Exploratory checks on published DerStandard aggregates and synthetic panels."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_breaks import analyse
from scripts.un_transfer import holm

DOCS = ROOT / "docs" / "research"
TOPICS = ("inland", "international", "sport", "web")
QUARTERS = tuple(str(q).lower() for q in pd.period_range("2019Q2", "2022Q1", freq="Q"))
REPETITIONS, BOOTSTRAPS, LAST = 80, 300, 11


def new_pairs(frame):
    """Use one Holm family across both batches of published pair tests."""
    index = ["quarter", "topic"]
    expected = pd.MultiIndex.from_product([QUARTERS, TOPICS], names=index)
    data = frame.set_index(index).sort_index()
    if not data.index.equals(expected):
        raise ValueError("Expected exactly one row per 2019Q2–2022Q1 quarter and topic")
    scores = ["new_score", "new_null", "new_rate_score", "new_p"]
    data = data[["new_pairs", "new_observations", *scores]].copy()
    if not ((data[scores] >= 0) & (data[scores] <= 1)).all().all():
        raise ValueError("Expected probabilities and scores in [0, 1]")
    data["holm48"] = holm(data.new_p.to_numpy())
    data["delta_null"] = data.new_score - data.new_null
    data["delta_rate"] = data.new_score - data.new_rate_score
    data["strong"] = (data.holm48 <= 0.05) & (data.delta_null >= 0.02) & (data.delta_rate > 0)
    return data.reset_index()


def scenarios():
    """Equal mean redraw probability across the 12 transitions."""
    smooth = 0.01 + 0.085 * np.linspace(0, 1, 12) ** 3
    pulse = np.full(12, (smooth.sum() - 0.15) / 11)
    pulse[LAST - 1] = 0.15
    return {"constant": np.full(12, smooth.mean()), "cubic": smooth, "pulse": pulse}


def panel(rng, rates, n=1500):
    """Match the generator in test_derstandard_breaks with a fixed initial quarter."""
    side = rng.choice([-1, 1], n)
    out = []
    for h in np.r_[0.0, rates]:
        side = np.where(rng.random(n) < h, rng.choice([-1, 1], n), side)
        error = rng.random((n, 2)) < 0.05
        z = np.where(error, -side[:, None], side[:, None])
        out.append(z * rng.choice([-1, 1], 2) * (rng.random(n) < 0.7)[:, None])
    return np.stack(out, axis=1).astype(float)


def simulate(task):
    name, rates, seed = task
    camps = panel(np.random.default_rng(seed), rates)
    dates, _ = analyse(camps, np.random.default_rng(100 + seed), BOOTSTRAPS)
    peak = dates.loc[dates.effect.idxmax()]
    last = dates.set_index("tau").loc[LAST]
    return {
        "scenario": name,
        "mean_h": rates.mean(),
        "any_date": dates["break"].any(),
        "at_peak": peak["break"],
        "at_last": last["break"],
        "peak_last": peak.tau == LAST,
        "effect_last_pp": 100 * last.effect,
    }


def summarize(rows):
    return (
        pd.DataFrame(rows)
        .groupby("scenario", sort=False, as_index=False)
        .agg(
            repetitions=("mean_h", "size"),
            mean_h=("mean_h", "first"),
            n_any_date=("any_date", "sum"),
            n_at_peak=("at_peak", "sum"),
            n_at_last=("at_last", "sum"),
            n_peak_last=("peak_last", "sum"),
            effect_last_mean_pp=("effect_last_pp", "mean"),
            effect_last_sd_pp=("effect_last_pp", "std"),
        )
        .assign(bootstraps=BOOTSTRAPS)
    )


if __name__ == "__main__":
    inputs = [pd.read_csv(DOCS / f"derstandard-persistence{s}.csv") for s in ("", "-extra")]
    pairs = new_pairs(pd.concat(inputs, ignore_index=True))
    tasks = [(k, h, i) for k, h in scenarios().items() for i in range(REPETITIONS)]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = summarize(pool.map(simulate, tasks))
    pairs.to_csv(DOCS / "derstandard-memory.csv", index=False, float_format="%.6f")
    results.to_csv(DOCS / "derstandard-memory-sim.csv", index=False, float_format="%.6f")
    print(pairs.groupby("topic").strong.sum())
    print(results.to_string(index=False))

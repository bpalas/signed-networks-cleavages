"""Prespecified predictive sensitivities for the UN study. No additional null tests."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.geometry import Unidentified

from scripts.studies.cleavage_pilot import fit, score
from scripts.studies.un_cleavage import AREAS, MODES, families, load_votes, write_table


def equal_volume(train, split, rng):
    """Draw whole decisions without reading their outcomes, independently in each period."""
    events = train[["event", "topic", "year"]].drop_duplicates()
    selected = []
    for _, block in events.groupby(events.year <= split):
        count = block.groupby("topic").size().min()
        for _, g in block.groupby("topic"):
            selected.extend(rng.choice(np.sort(g.event), size=count, replace=False))
    return train[train.event.isin(selected)]


def variants(train, sources, split, step):
    yield "median", 0, train, sources
    for topic in sources:
        yield "omit", topic, train[train.topic != topic], [t for t in sources if t != topic]
    for draw in range(10):
        rng = np.random.default_rng([step, draw, 12])
        yield "balanced", draw, equal_volume(train, split, rng), sources


def contrast(fitted, targets):
    rows = [score(fitted, target, seed=None, positions=None) for target in targets]
    if any(row["evaluated"] == 0 for row in rows):
        return np.nan
    return min(row["gain"] for row in rows)


def controls(data, meta, pairs, seed):
    """Fixed forecast for destination filters. Refit on modified sources for input controls."""
    data = data[["year", "event", "actor", "topic", "choice"]]
    for k, row in enumerate(pairs.itertuples()):
        end = row.origin
        step = seed + 3 * k
        names = [row.first, row.second]
        sources = sorted(set(AREAS) - set(names))
        train = data[data.year.between(end - 9, end) & data.topic.isin(sources)]
        future = data[data.year.between(end + 1, row.test_end) & data.topic.isin(names)]
        targets = {
            mode: [
                future[(future.topic == topic) & future.event.isin(meta.loc[meta[mode], "event"])]
                for topic in names
            ]
            for mode in MODES
        }
        base = {"origin": end, "first": row.first, "second": row.second, "primary": row.min_gain}
        try:
            fitted = fit(train, sources, end - 5, end, step)
        except Unidentified:
            fitted = None
        for mode in MODES:
            value = contrast(fitted, targets[mode]) if fitted is not None else np.nan
            if mode == "new" and not np.isclose(value, row.min_gain, atol=1e-9, equal_nan=True):
                raise ValueError("Primary prediction does not match the input table")
            yield {**base, "mode": mode, "run": 0, "gain": value}
        for mode, run, history, active in variants(train, sources, end - 5, step):
            try:
                model = fit(history, active, end - 5, end, step, median_rates=mode == "median")
                value = contrast(model, targets["new"])
            except Unidentified:
                value = np.nan
            yield {**base, "mode": mode, "run": run, "gain": value}


def compare(controls):
    """Use the same pair rows for each comparison, weighting each available pair equally."""
    records = []
    for (origin, mode), g in controls.groupby(["origin", "mode"]):
        per_pair = g.groupby(["first", "second"])[["primary", "gain"]].mean()
        common = per_pair.dropna()
        records.append(
            {
                "origin": origin,
                "mode": mode,
                "fits": len(g),
                "scored": g.gain.notna().sum(),
                "pairs": per_pair.gain.notna().sum(),
                "positive": per_pair.gain.gt(1e-12).sum(),
                "common": len(common),
                "primary_on_common": common.primary.mean(),
                "variant_on_common": common.gain.mean(),
            }
        )
    return pd.DataFrame(records)


if __name__ == "__main__":
    folder, seed = Path(sys.argv[1]), int(sys.argv[2])
    data = load_votes()
    pairs = pd.read_csv(folder / "pairs.csv")
    results = pd.DataFrame(controls(data, families(data), pairs, seed))
    write_table(folder, "sensitivity_runs", results)
    write_table(folder, "sensitivity", compare(results))

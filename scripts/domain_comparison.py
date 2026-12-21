"""Common estimand across voting and preference panels."""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from scripts.genre_transfer import GENRES, forecast, ratings, tables
from scripts.un_transfer import adjacency, axis, blocks, fit, sensitivities
from scripts.vote_replication import panels, supreme_court, united_nations

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def ideal_accuracy(n, mean_alignment):
    """Balanced binary layers, complete pairs, uniform random training layer."""
    if n < 4 or n % 2:
        raise ValueError("Need even n >= 4")
    return 0.5 + ((n - 1) * mean_alignment - 1) / (2 * (n - 2))


def political_inputs():
    data = blocks(united_nations(1990, 2019, whole=True))
    topics = sorted({t for _, t in data})
    for year in range(1995, 2020, 5):
        for target in topics:
            others = [t for t in topics if t != target]
            actors, _, _, _ = fit(data, year, others)
            x = [data[year, t].reindex(actors).to_numpy(float) for t in others]
            yield "UN", year, target, x, data[year, target].reindex(actors).to_numpy(float)
    topics, layers, _ = panels(supreme_court())
    for period, year in enumerate([1995, 2000]):
        for i, target in enumerate(topics):
            yield (
                "SCOTUS",
                year,
                target,
                [pair[period] for j, pair in enumerate(layers) if j != i],
                layers[i][period],
            )


def diagnostic():
    # Post hoc comparison with the same camp sizes, fitted on training ratings only.
    data = tables(ratings(), GENRES, 10)
    data = {g: x[:, np.isfinite(x).sum(axis=0) >= 30] for g, x in data.items()}

    yield from political_inputs()
    for target, test in data.items():
        yield "MovieLens", "pooled", target, [data[t] for t in GENRES if t != target], test


def baseline_results():
    rng = np.random.default_rng(576)
    for source, year, target, inputs, test in diagnostic():
        pred, _ = forecast([axis(adjacency(x)) for x in inputs])
        rates = np.nanmean(np.hstack(inputs), axis=1)
        low = 1 if rates[pred > 0].mean() < rates[pred < 0].mean() else -1
        count = (pred == low).sum()
        order = np.argsort(rates + rng.random((100, len(pred))) * 1e-10, axis=1)
        baseline = np.full(order.shape, -low, dtype=float)
        np.put_along_axis(baseline, order[:, :count], low, axis=1)
        a, b, _ = sensitivities(np.vstack([pred, baseline]), test)
        scores = ((a + b) / 2).mean(axis=1)
        yield {
            "source": source,
            "year": year,
            "topic": target,
            "agreement": (baseline == pred).mean(),
            "network": scores[0],
            "rate_only": scores[1:].mean(),
            "gain": scores[0] - scores[1:].mean(),
        }


def compare():
    frame = pd.read_csv(ROOT / "margins.csv").query("method=='current'").copy()
    align = []
    for name, year, topic, inputs, _ in political_inputs():
        pred, a = forecast([axis(adjacency(x)) for x in inputs])
        align.append(
            {
                "source": name,
                "year": year,
                "topic": topic,
                "alignment": a,
                "check_camp": min((pred < 0).sum(), (pred > 0).sum()),
            }
        )
    frame = frame.merge(
        pd.DataFrame(align), on=["source", "year", "topic"], validate="1:1", how="left"
    )
    if not frame.smaller_camp.eq(frame.check_camp).all():
        raise ValueError("Disagreement with archived partitions")
    frame["panel"] = "full"
    movies = pd.read_csv(ROOT / "genres.csv")
    fields = [
        "source",
        "year",
        "panel",
        "topic",
        "alignment",
        "score",
        "reference",
        "excess",
        "holm",
    ]
    return pd.concat([frame[fields], movies[fields]], ignore_index=True)


def summary(frame):
    for (source, year, panel), g in frame.groupby(["source", "year", "panel"], sort=False):
        if len(g) != 6:
            raise ValueError("Expected six exclusions")
        yield {
            "source": source,
            "year": year,
            "panel": panel,
            "alignment": g.alignment.mean(),
            "transfer": g.score.mean(),
            "reference": g.reference.mean(),
            "excess": g.excess.mean(),
            "positive": (g.holm < 0.05).sum(),
            "spearman": spearmanr(g.alignment, g.excess).statistic,
        }


if __name__ == "__main__":
    result = compare()
    pd.DataFrame(baseline_results()).to_csv(
        ROOT / "rate-baseline.csv", index=False, float_format="%.8f"
    )
    result.to_csv(ROOT / "domain-layers.csv", index=False, float_format="%.8f")
    pd.DataFrame(summary(result)).to_csv(
        ROOT / "domain-summary.csv", index=False, float_format="%.8f"
    )

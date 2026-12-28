"""Pilot 11. A time cut and a double topic exclusion on already explored roll calls."""

import argparse
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.geometry import Geometry, Unidentified, geometry, overlap
from signed_roles.margins import margin_support
from signed_roles.paths import DATA_RAW
from signed_roles.sources import sha256

from scripts.margin_transfer import path
from scripts.un_transfer import adjacency, axis, holm, sensitivities, side
from scripts.vote_replication import supreme_court

AREAS = ("civil_rights", "criminal", "economic", "federalism", "first_amendment", "judicial")
# Inclusive term bounds for prior, origin and test.
WINDOWS = ((1995, 1996, 1999, 2004), (2010, 2010, 2011, 2014))
SCDB = "SCDB_2015_03_justiceCentered_Docket.csv.gz"
DIGEST = "0ae59c1c5012f08de2e1a41e4f52a7d8be28a2dd0e616ebe3f4ccd25130e8a2f"


@dataclass(frozen=True)
class Forecast:
    actors: pd.Index
    previous: Geometry
    current: Geometry
    disagreement: float
    predictions: np.ndarray  # current, previous, and 100 historical rate rules


def validate(votes):
    """Never split a decision by topic or date, including across the temporal cut."""
    if votes[["actor", "year", "topic", "event"]].isna().any().any():
        raise ValueError("Missing unit, topic, actor or year")
    if votes.duplicated(["event", "actor"]).any():
        raise ValueError("Duplicate actor in decision")
    if votes.groupby("event")[["year", "topic"]].nunique().gt(1).any().any():
        raise ValueError("Decision shared between folds")
    if not votes.choice.dropna().isin([-1, 1]).all():
        raise ValueError("Expected binary votes or missing values")


def matrix(data, actors):
    return (
        data.pivot(index="actor", columns="event", values="choice")
        .reindex(actors)
        .to_numpy(dtype=float)
    )


def fit(history, sources, split, end, seed, *, median_rates=False):
    """Actor eligibility and all features use only the specified training layers."""
    if not len(sources) or len(set(sources)) != len(sources):
        raise ValueError("Expected distinct training layers")
    if not history.topic.isin(sources).all() or (history.year > end).any():
        raise ValueError("Unexpected topic or future decision in training")
    pieces = [
        history[(history.topic == topic) & ((history.year <= split) == prior)]
        for prior in (True, False)
        for topic in sources
    ]
    panel = set.intersection(*(set(frame.dropna(subset=["choice"]).actor) for frame in pieces))
    actors = pd.Index(sorted(panel))
    if len(actors) < 3:
        raise Unidentified("insufficient training panel")
    tables = [matrix(frame, actors) for frame in pieces]
    scores = []
    for x in tables:
        if not np.isfinite(x).any():
            raise Unidentified("empty training layer")
        try:
            scores.append(axis(adjacency(x)))
        except ValueError as exc:
            raise Unidentified(str(exc)) from exc
    n = len(sources)
    previous, current = geometry(scores[:n]), geometry(scores[n:])
    z = side(current.axis)
    if not (np.any(z > 0) and np.any(z < 0)):
        raise Unidentified("empty camp")
    x = np.hstack(tables[n:])
    yes, no = (x == 1).sum(axis=0), (x == -1).sum(axis=0)
    total = yes + no
    valid = total >= 2
    disagreement = np.mean(2 * yes[valid] * no[valid] / (total[valid] * (total[valid] - 1)))
    rates = np.nanmean(x, axis=1)
    if median_rates:
        # Post hoc sensitivity. The lower half is independent of the fitted camps.
        active = np.arange(len(actors))
        n_low = len(active) // 2
    else:
        # Match the size of the camp with the lower mean rate. Preserve abstentions.
        low = 1 if rates[z > 0].mean() < rates[z < 0].mean() else -1
        active = np.flatnonzero(z)
        n_low = (z == low).sum()
    rng = np.random.default_rng(seed)
    ordering = np.argsort(rates[active] + rng.random((100, len(active))) * 1e-10, axis=1)
    baseline = np.zeros((100, len(actors)))
    baseline[:, active] = 1
    np.put_along_axis(baseline, active[ordering[:, :n_low]], -1, axis=1)
    predictions = np.vstack([z, side(previous.axis), baseline])
    return Forecast(actors, previous, current, disagreement, predictions)


def score(forecast, target, seed, positions, *, diagnostics=False):
    """Apply fixed predictions first. Test margins enter only the conditional reference."""
    if positions is not None and positions < 2:
        raise ValueError("At least two positions required")
    x = matrix(target, forecast.actors)
    valid = (x == 1).any(axis=0) & (x == -1).any(axis=0) & (np.isfinite(x).sum(axis=0) >= 3)
    row = {
        "cases": x.shape[1],
        "evaluated": int(valid.sum()),
        "p": 1.0,
        "status": "no divided cases",
    }
    if not valid.any():
        return row
    x = x[:, valid]
    a, b, _ = sensitivities(forecast.predictions, x)
    values = ((a + b) / 2).mean(axis=1)
    if diagnostics:
        row["switches"], row["unique_table"] = margin_support(x)
        row["minority5"] = int((np.minimum((x == 1).sum(axis=0), (x == -1).sum(axis=0)) >= 5).sum())
    if positions is None:
        # Descriptive variants do not perform a second family of null tests.
        return {
            "cases": row["cases"],
            "evaluated": row["evaluated"],
            "ba": values[0],
            "gain": values[0] - values[2:].mean(),
            "status": "descriptive",
        }
    draws, observed = path(forecast.predictions[:1], x, seed, size=positions)
    if not np.isfinite(draws).all() or not np.isclose(draws[observed, 0], values[0]):
        raise ValueError("Invalid path statistic")
    ref = draws.mean()
    row.update(
        ba=values[0],
        prior_ba=values[1],
        rate_ba=values[2:].mean(),
        null_ba=ref,
        excess=values[0] - ref,
        gain=values[0] - values[2:].mean(),
    )
    if diagnostics:
        row["null_sd"] = draws.std()
    if np.ptp(draws) < 1e-12:
        row.update(status="immobile null")
    else:
        row.update(status="ok", p=float(np.mean(draws[:, 0] >= values[0] - 1e-12)))
    return row


def evaluate(
    data,
    areas=AREAS,
    windows=WINDOWS,
    *,
    seed,
    positions,
    median_rates=False,
    test_events=None,
    diagnostics=False,
):
    """One shared fit per pair, regardless of which future decisions are evaluable."""
    validate(data)
    if positions is None:
        raise ValueError("Primary evaluation requires a conditional test")
    # An optional restriction on destination cases must never affect actor eligibility.
    destinations = data if test_events is None else data[data.event.isin(test_events)]
    if len(areas) < 4 or len(set(areas)) != len(areas):
        raise ValueError("Need at least four distinct topics")
    rows = []
    for start, split, end, finish in windows:
        if not start <= split < end < finish:
            raise ValueError("Invalid year boundaries")
        partitions = {}
        for pair in combinations(sorted(areas), 2):
            sources = sorted(set(areas) - set(pair))
            train = data[data.year.between(start, end) & data.topic.isin(sources)]
            row = {"origin": end, "test_end": finish, "first": pair[0], "second": pair[1], "p": 1.0}
            step = seed + 3 * len(rows)
            rows.append(row)
            try:
                fitted = fit(train, sources, split, end, step, median_rates=median_rates)
            except Unidentified as exc:
                row.update(status=str(exc))
                continue
            now = fitted.current
            # Count distinct rules, invariant to flipping every camp. Export only local IDs.
            z = fitted.predictions[0]
            signature = (tuple(fitted.actors), tuple(z * z[np.flatnonzero(z)[0]]))
            row.update(
                partition=partitions.setdefault(signature, 1 + len(partitions)),
                actors=len(fitted.actors),
                classified=np.count_nonzero(fitted.predictions[0]),
                disagreement=fitted.disagreement,
                concentration=now.concentration,
                dimension=now.dimension,
                gap=now.gap,
                memory=overlap(fitted.previous, now),
            )
            if diagnostics:
                current = train[(train.year > split) & train.choice.notna()]
                row.update(
                    activity=current.actor.isin(fitted.actors).sum() / len(fitted.actors),
                    coverage=len(fitted.actors) / current.actor.nunique(),
                    small_share=min((z > 0).sum(), (z < 0).sum()) / np.count_nonzero(z),
                )
            for j, name in enumerate(("a", "b")):
                target = destinations[
                    destinations.year.between(end + 1, finish) & (destinations.topic == pair[j])
                ]
                result = score(fitted, target, step + j + 1, positions, diagnostics=diagnostics)
                row.update({f"{name}_{k}": v for k, v in result.items()})
            row["min_gain"] = (
                min(row["a_gain"], row["b_gain"])
                if ("a_gain" in row and "b_gain" in row)
                else np.nan
            )
            if row["a_status"] == row["b_status"] == "ok":
                row.update(
                    status="ok",
                    p=max(row["a_p"], row["b_p"]),
                    min_excess=min(row["a_excess"], row["b_excess"]),
                )
            else:
                row["status"] = "indeterminate"
    frame = pd.DataFrame(rows)
    frame["holm"] = holm(frame.p)
    frame["passes_null"] = (frame.holm <= 0.05) & (frame.get("min_excess", np.nan) > 0)
    return frame


def summarize(frame):
    """Descriptive summaries only. Each decision reappears in several topic exclusions."""
    for origin, g in frame.groupby("origin"):
        row = {"origin": origin, "pairs": len(g), "both_vs_null": int(g.passes_null.sum())}
        measured = g[g.status == "ok"].copy()
        row["measured"] = len(measured)
        if len(measured):
            row["partitions"] = measured.partition.nunique()
            row["both_vs_rate"] = int((measured.min_gain > 1e-12).sum())
            for name in ("ba", "prior_ba", "rate_ba", "null_ba"):
                row[name] = measured[[f"a_{name}", f"b_{name}"]].to_numpy().mean()
            # Equal values can differ by floating-point noise after averaging ties.
            measured["product"] = measured.concentration * measured.memory
            for metric in ("disagreement", "concentration", "memory", "product"):
                for target in ("min_gain", "min_excess"):
                    cols = measured[[metric, target]].round(8)
                    row[f"rho_{metric}_{target}"] = cols.rank().corr().iloc[0, 1]
        yield row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--positions", type=int, required=True)
    parser.add_argument(
        "--median-rates", action="store_true", help="Split rates without using camp sizes"
    )
    args = parser.parse_args()
    data = supreme_court(1995, 2014)
    if sha256(DATA_RAW / "vote_layers" / SCDB) != DIGEST:
        raise ValueError("Unexpected SCDB release")
    frame = evaluate(
        data[data.topic.isin(AREAS)],
        seed=args.seed,
        positions=args.positions,
        median_rates=args.median_rates,
    )
    args.output.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.output / "pairs.csv", index=False, float_format="%.8f")
    summary = pd.DataFrame(summarize(frame))
    summary.to_csv(args.output / "summary.csv", index=False, float_format="%.8f")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()

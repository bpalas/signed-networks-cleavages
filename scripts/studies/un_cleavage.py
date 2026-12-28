"""Pilot 12. Two unseen UN issues at each origin, first descriptions only."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_RAW
from signed_roles.sources import sha256

from scripts.continuity_audit import title_key
from scripts.studies.cleavage_pilot import evaluate
from scripts.studies.un_reliability import ORIGINS, reliability
from scripts.vote_replication import united_nations

AREAS = ("co", "di", "ec", "hr", "me", "nu")
WINDOWS = tuple((t - 9, t - 5, t, t + 5) for t in ORIGINS)
DIGESTS = {
    "issues.csv": "1fb5375c63db4a1b5c52070ca39f23507ef5404461ea8fabcedcb51935f6efa9",
    "roll_calls.csv": "f01ce91df40ca947344ab690884b6fc06b0f9eb43282ff9b38f09b60df4b5363",
    "unvotes.csv": "616ff62cd9d5f0218439f8de2117e9b886478c1b1a4dab896445e92375fd4817",
}
MODES = ("new", "all", "within", "original", "strict")


def load_votes():
    data = united_nations(1990, 2019, whole=True)
    for name, digest in DIGESTS.items():
        if sha256(DATA_RAW / "vote_layers" / name) != digest:
            raise ValueError(f"Unexpected UN release for {name}")
    if set(data.topic) != set(AREAS):
        raise ValueError("Unexpected UN issues")
    return data


def families(data):
    """Only metadata determines the first eligible date. Never look ahead or inspect votes."""
    columns = ["event", "date", "year", "unres", "topic", "descr", "short"]
    meta = data[columns].drop_duplicates().sort_values(["date", "event"]).reset_index(drop=True)
    if meta.event.duplicated().any() or meta.unres.isna().any() or meta.unres.duplicated().any():
        raise ValueError("Expected a single resolution and metadata record per vote")
    if meta.descr.isna().any():
        raise ValueError("Missing description")
    meta["block"] = meta.year // 5 * 5

    def normalize(titles):
        return pd.Series(
            [title_key(s, e) if pd.notna(s) else None for s, e in zip(titles, meta.event)],
            index=meta.index,
        ).replace("", None)

    # A/.. is an agenda item common to several titles. A transcript has no reliable title.
    source = meta.descr.mask(meta.descr.str.startswith("A/"), meta.short)
    family = normalize(source.mask(meta.descr.str.startswith("The President:")))
    short = normalize(meta.short)
    meta["family"] = family
    meta["all"] = True
    meta["original"] = ~normalize(meta.descr).duplicated()
    meta["new"] = family.notna() & ~family.duplicated()
    meta["within"] = family.notna() & ~meta.duplicated(["block", "family"])
    meta["strict"] = meta.new & short.notna() & ~short.duplicated()
    return meta


def primary(data, meta, seed, positions):
    pairs = evaluate(
        data,
        AREAS,
        WINDOWS,
        seed=seed,
        positions=positions,
        test_events=meta.loc[meta.new, "event"],
        diagnostics=True,
    )
    # Keep a usable schema even if every fit or every destination is unidentified.
    columns = [
        "partition",
        "disagreement",
        "activity",
        "coverage",
        "small_share",
        "concentration",
        "memory",
        "min_gain",
        *(f"{k}_{v}" for k in ("a", "b") for v in ("ba", "rate_ba", "prior_ba")),
    ]
    for column in columns:
        if column not in pairs:
            pairs[column] = np.nan
    return pairs


def summarize(pairs):
    """Separate observable gains from the narrower support for a variable null."""
    records = []
    for origin, g in pairs.groupby("origin"):
        measured = g[g.min_gain.notna()]
        row = {
            "origin": origin,
            "pairs": len(g),
            "predictive": len(measured),
            "testable": int(g.status.eq("ok").sum()),
            "passes_null": int(g.passes_null.sum()),
            "beats_rates": int(measured.min_gain.gt(1e-12).sum()),
            "beats_previous": int(
                (
                    (measured.a_ba > measured.a_prior_ba + 1e-12)
                    & (measured.b_ba > measured.b_prior_ba + 1e-12)
                ).sum()
            ),
            "partitions": g.partition.nunique(),
        }
        for metric in ("ba", "rate_ba", "prior_ba"):
            row[metric] = (
                measured[[f"a_{metric}", f"b_{metric}"]].to_numpy().mean()
                if len(measured)
                else np.nan
            )
        records.append(row)
    return pd.DataFrame(records)


def write_table(folder, name, table):
    table.to_csv(folder / f"{name}.csv", index=False, float_format="%.10f")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--positions", type=int, required=True)
    args = parser.parse_args()
    if args.positions < 1200:
        parser.error("60 Holm tests at 5% require at least 1200 positions")
    args.output.mkdir(parents=True, exist_ok=True)
    data = load_votes()
    meta = families(data)
    coverage = meta.groupby(["block", "topic"])[list(MODES)].sum().reset_index()
    write_table(args.output, "coverage", coverage)
    pairs = primary(data, meta, args.seed, args.positions)
    write_table(args.output, "pairs", pairs)
    summary = summarize(pairs)
    write_table(args.output, "summary", summary)
    write_table(args.output, "reliability", reliability(pairs))
    print(summary.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()

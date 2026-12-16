"""Verdict of the thesis definition of cleavage (DF4) from the per-unit tests
written by julia/df4.jl: Benjamini-Hochberg within each network, clause and
statistic, then the gradual typology of the thesis."""

from __future__ import annotations

import numpy as np
import pandas as pd

ALPHA = 0.05
MAJORITY = 0.5
CLAUSES = ("cl1", "cl2", "cl3", "cl4")
STATISTICS = {"cl1": ("pol_e",), "cl2": ("align",), "cl3": ("r", "agreement"), "cl4": ("concordance",)}
LADDER = (
    ("cl1", "polarizacion estructural"),
    ("cl3", "clivaje debil"),
    ("cl2", "clivaje"),
    ("cl4", "clivaje anclado"),
)
NONE = "sin polarizacion"


def benjamini_hochberg(p: pd.Series) -> pd.Series:
    values = p.to_numpy(dtype=float)
    out = np.full(len(values), np.nan)
    ok = ~np.isnan(values)
    m = ok.sum()
    if m:
        order = np.argsort(values[ok])
        ranked = values[ok][order] * m / np.arange(1, m + 1)
        adjusted = np.minimum.accumulate(ranked[::-1])[::-1].clip(max=1)
        q = np.empty(m)
        q[order] = adjusted
        out[ok] = q
    return pd.Series(out, index=p.index)


def tested_units(rows: pd.DataFrame) -> pd.DataFrame:
    """The rows behind each clause, with q and whether the unit passes."""
    keep = [(c, s) for c, stats in STATISTICS.items() for s in stats]
    rows = rows[[tuple(x) in keep for x in rows[["clause", "statistic"]].to_numpy()]].copy()
    rows["unit"] = rows["unit"].astype(str)
    rows["q"] = rows.groupby(["network_id", "clause", "statistic"])["p"].transform(benjamini_hochberg)
    rows["significant"] = rows["q"] < ALPHA
    return rows


def clause_table(rows: pd.DataFrame) -> pd.DataFrame:
    """One row per network and clause: units tested, share passing, verdict
    (si, no, n/e). A unit of Cl3 passes only if r and agreement both do."""
    units = tested_units(rows)
    per_unit = units.groupby(["network_id", "clause", "unit"])["significant"].all().reset_index()
    table = per_unit.groupby(["network_id", "clause"])["significant"].agg(units="size", share="mean").reset_index()
    table["verdict"] = np.where(table["share"] >= MAJORITY, "si", "no")
    networks = rows["network_id"].unique()
    full = pd.MultiIndex.from_product([networks, CLAUSES], names=["network_id", "clause"]).to_frame(index=False)
    table = full.merge(table, how="left")
    table["units"] = table["units"].fillna(0).astype(int)
    table["verdict"] = table["verdict"].fillna("n/e")
    return table


def level(verdicts: dict[str, str]) -> tuple[str, str]:
    """Level reached on the thesis ladder, and the highest level the evaluable
    clauses would allow (the ceiling set by missing data)."""
    reached, ceiling = NONE, NONE
    climbing = True
    for clause, name in LADDER:
        verdict = verdicts[clause]
        if verdict == "n/e":
            break
        ceiling = name
        if climbing and verdict == "si":
            reached = name
        else:
            climbing = False
    return reached, ceiling


def verdicts(rows: pd.DataFrame) -> pd.DataFrame:
    table = clause_table(rows)
    wide = table.pivot(index="network_id", columns="clause", values="verdict")[list(CLAUSES)]
    out = wide.reset_index()
    reached = [level(dict(zip(CLAUSES, r, strict=True))) for r in wide.to_numpy()]
    out["level"] = [r for r, _ in reached]
    out["ceiling"] = [c for _, c in reached]
    out["beyond_ladder"] = [
        "+".join(c for c in CLAUSES if row[c] == "si" and c not in _ladder_used(row["level"]))
        for _, row in out.iterrows()
    ]
    shares = table.pivot(index="network_id", columns="clause", values="share").add_suffix("_share")
    return out.merge(shares.reset_index(), on="network_id")


def _ladder_used(reached: str) -> set[str]:
    used = set()
    for clause, name in LADDER:
        if reached == NONE:
            break
        used.add(clause)
        if name == reached:
            break
    return used

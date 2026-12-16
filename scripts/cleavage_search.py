import argparse
from pathlib import Path

import numpy as np
import pandas as pd

MIN_FREE = 0.40
FULL_FREE = 0.80
AXIS_Z = 3.0
AXIS_RATIO = 1.05
CAMPS_Z = -3.0
SYMMETRY_MIN = 0.5
EXTENT_MIN = 0.30

LEVELS = ["fuerte", "debil", "eje sin bandos", "sin clivaje", "indeterminado"]
INVALID_NULL = {"finance": "nulo SCM-FT inadecuado para correlaciones", "competition": "signos invalidos"}


def zscore(df, field):
    sd = df[f"{field}_null_sd"].where(df[f"{field}_null_sd"] > 1e-9, np.nan)
    return (df[f"{field}_obs"] - df[f"{field}_null_mean"]) / sd


def evaluate(df):
    df = df.copy()
    df["axis_z"] = zscore(df, "lambda1")
    df["axis_ratio"] = df["lambda1_obs"] / df["lambda1_null_mean"]
    df["camps_z"] = zscore(df, "frustration")
    df["symmetry_z"] = zscore(df, "balance")
    df["frustration_drop"] = (df["frustration_null_mean"] - df["frustration_obs"]) / df["frustration_null_mean"]

    df["c1_axis"] = (df["axis_z"] >= AXIS_Z) & (df["axis_ratio"] >= AXIS_RATIO)
    df["c2_camps"] = df["camps_z"] <= CAMPS_Z
    df["c3_symmetry"] = df["balance_obs"] >= SYMMETRY_MIN
    df["c4_extent"] = df["coverage_obs"] >= EXTENT_MIN
    df["clauses"] = df[["c1_axis", "c2_camps", "c3_symmetry", "c4_extent"]].sum(axis=1)

    df["index"] = df["balance_obs"] * df["frustration_drop"].clip(lower=0)
    df["power"] = np.select([df["null_free_edges"] < MIN_FREE, df["null_free_edges"] < FULL_FREE],
                            ["sin potencia", "baja"], "plena")
    df["level"] = np.select(
        [df["null_free_edges"] < MIN_FREE,
         df["clauses"] == 4,
         df["c2_camps"] & (df["clauses"] >= 2),
         df["c1_axis"]],
        ["indeterminado", "fuerte", "debil", "eje sin bandos"],
        "sin clivaje")
    failed = {"c1_axis": "sin eje", "c2_camps": "sin bandos", "c3_symmetry": "asimetrico", "c4_extent": "localizado"}
    df["failed"] = df[list(failed)].apply(
        lambda r: "+".join(label for col, label in failed.items() if not r[col]), axis=1)
    return df


def summarize(periods):
    rank = {level: i for i, level in enumerate(LEVELS)}
    rows = []
    for (net, domain), g in periods.groupby(["network_id", "domain"]):
        informative = g[g["level"] != "indeterminado"]
        base = informative if len(informative) else g
        modal = base["level"].value_counts().reindex(LEVELS).fillna(0).idxmax()
        row = {"network_id": net, "domain": domain, "periods": len(g), "informative": len(informative),
               "level": modal, "n": int(g["n"].median()), "free": g["null_free_edges"].median()}
        for level in LEVELS[:4]:
            row[f"share_{level}"] = (informative["level"] == level).mean() if len(informative) else np.nan
        for col in ["c1_axis", "c2_camps", "c3_symmetry", "c4_extent"]:
            row[col] = base[col].mean()
        for col in ["axis_z", "camps_z", "balance_obs", "coverage_obs", "frustration_drop", "index"]:
            row[col] = base[col].median()
        row["failed"] = base.loc[base["level"] == modal, "failed"].mode().iloc[0]
        row["note"] = INVALID_NULL.get(domain, "")
        row["order"] = rank[modal] + (10 if row["note"] else 0)
        rows.append(row)
    out = pd.DataFrame(rows).sort_values(["order", "index"], ascending=[True, False])
    out.insert(0, "rank", range(1, len(out) + 1))
    return out.drop(columns="order")


def domains(processed):
    return {p.name.split(".")[0]: p.parent.name for p in Path(processed).glob("*/*.edges.arrow")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("csv", nargs="+")
    ap.add_argument("--processed", default="data/processed")
    args = ap.parse_args()

    df = pd.concat([pd.read_csv(f) for f in args.csv], ignore_index=True)
    df["domain"] = df["network_id"].map(domains(args.processed)).fillna("unknown")
    periods = evaluate(df)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    periods.to_csv(out / "search_by_period.csv", index=False)
    ranking = summarize(periods)
    ranking.to_csv(out / "ranking.csv", index=False)

    show = ["rank", "network_id", "domain", "level", "informative", "periods", "free", "c1_axis", "c2_camps",
            "c3_symmetry", "c4_extent", "axis_z", "camps_z", "balance_obs", "coverage_obs", "index", "failed", "note"]
    with pd.option_context("display.width", 250, "display.max_columns", 30):
        print(ranking[show].round(2).to_string(index=False))


if __name__ == "__main__":
    main()

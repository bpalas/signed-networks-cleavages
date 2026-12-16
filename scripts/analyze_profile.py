import sys

import numpy as np
import pandas as pd

out = sys.argv[1]
prev = sys.argv[2]

prof = pd.concat([pd.read_csv(f"{out}/{p}.csv") for p in ("small", "mid", "big")], ignore_index=True)
cls = pd.read_csv(f"{prev}/summary_by_period.csv")[["network_id", "t", "null_free_edges", "axes", "cls"]]
df = prof.merge(cls, on=["network_id", "t"], how="left")

fields = ["balance", "coverage", "bimodality", "neg_across", "pos_within", "cross_edges",
          "frustration", "hub_corr", "u2_spread", "u2_split"]
for f in fields + ["lambda1"]:
    df[f"{f}_z"] = (df[f"{f}_obs"] - df[f"{f}_null_mean"]) / df[f"{f}_null_sd"].replace(0, np.nan)
    df[f"{f}_ex"] = df[f"{f}_obs"] - df[f"{f}_null_mean"]
df["has_axis"] = df["axes"] >= 1
df.to_csv(f"{out}/profile_by_period.csv", index=False)

cols = {"periods": ("t", "size"), "n": ("n", "median"), "neg": ("neg_share", "median"),
        "free": ("null_free_edges", "median"), "axis_share": ("has_axis", "mean")}
for f in ["balance", "coverage", "bimodality", "neg_across", "pos_within", "frustration", "hub_corr",
          "u2_spread", "u2_split"]:
    cols[f] = (f"{f}_obs", "median")
for f in ["neg_across", "pos_within", "frustration", "balance", "coverage", "hub_corr"]:
    cols[f"{f}_ex"] = (f"{f}_ex", "median")
    cols[f"{f}_z"] = (f"{f}_z", "median")
summary = df.groupby("network_id").agg(**cols).reset_index()
summary.to_csv(f"{out}/profile_summary.csv", index=False)

show = ["network_id", "periods", "n", "neg", "free", "axis_share", "balance", "coverage", "bimodality",
        "neg_across", "neg_across_ex", "pos_within", "pos_within_ex", "frustration_ex", "frustration_z",
        "hub_corr", "u2_spread", "u2_split"]
with pd.option_context("display.width", 250, "display.max_columns", 40):
    print(summary[show].sort_values("axis_share", ascending=False).round(2).to_string(index=False))

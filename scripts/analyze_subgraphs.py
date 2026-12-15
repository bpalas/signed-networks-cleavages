import re
import sys

import pandas as pd

out = sys.argv[1]
axes = pd.read_csv(f"{out}/axes.csv")
tri = pd.read_csv(f"{out}/triangles.csv")
df = axes.merge(tri[["network_id", "t", "l", "triangles", "triangle_sign_mean", "triangle_sign_null"]],
                on=["network_id", "t"])
parts = df.network_id.str.extract(r"^(?P<source>.+)-ball(?P<size>\d+)$")
df["source"], df["size"] = parts["source"], parts["size"].astype(int)
df["r1"] = [float(o.split(";")[0]) / float(m.split(";")[0]) for o, m in zip(df.lambda_obs, df.lambda_null_median)]
df["delta_tri"] = df["triangle_sign_mean"] - df["triangle_sign_null"]
df["c"] = 2 * df["l"] / df["n"]
df["has_axis"] = df["axes"] >= 1
df["informative"] = df["null_free_edges"] >= 0.4
df.to_csv(f"{out}/subgraphs.csv", index=False)

summary = (df.groupby(["source", "size"])
           .agg(reps=("t", "size"), c=("c", "median"), free=("null_free_edges", "median"),
                informative=("informative", "mean"), delta_tri=("delta_tri", "median"),
                axis_all=("has_axis", "mean"), r1=("r1", "median"))
           .reset_index())
inf = df[df.informative].groupby(["source", "size"]).agg(n_inf=("t", "size"), axis_informative=("has_axis", "mean"),
                                                         r1_informative=("r1", "median"))
summary = summary.merge(inf, on=["source", "size"], how="left")
summary.to_csv(f"{out}/summary.csv", index=False)
with pd.option_context("display.width", 200):
    print(summary.round(3).to_string(index=False))

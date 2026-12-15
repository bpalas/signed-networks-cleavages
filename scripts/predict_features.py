import sys

import numpy as np
import pandas as pd

RELATION = {
    "senate-108": "alignment", "cow-gallo": "alignment", "us-senate-cosponsorship": "alignment",
    "us-senate-rollcall": "alignment", "convote-mentions": "alignment", "slovene-parties": "alignment",
    "new-guinea-tribes": "sentiment", "sampson-monastery": "sentiment", "newcomb-fraternity": "sentiment",
    "flying-teams": "sentiment", "eastern-college": "sentiment", "collins-acquaintance": "sentiment",
    "collins-master-pupil": "sentiment",
    "bitcoin-otc-gallo": "evaluation", "bitcoin-alpha-gallo": "evaluation", "wiki-rfa": "evaluation",
    "slashdot-zoo": "evaluation", "slashdot-090221": "evaluation", "epinions": "evaluation", "wiki-elec": "evaluation",
    "wiki-users": "interaction", "wikiconflict": "interaction", "reddit-hyperlinks": "interaction",
    "lemmy-blocks": "interaction",
    "collectri-human": "regulation", "aref-ecoli": "regulation", "aref-egfr": "regulation",
    "aref-macrophage": "regulation", "aref-yeast": "regulation", "trrust-human": "regulation",
    "trrust-mouse": "regulation", "omnipath": "regulation",
    "cranium-males": "correlation", "cranium-females": "correlation", "cranium-europe-males": "correlation",
    "ff49-semester-top150": "correlation_market_removed",
}
DOMAIN_POLITICS = {"senate-108", "cow-gallo", "us-senate-cosponsorship", "us-senate-rollcall", "convote-mentions",
                   "slovene-parties"}

out = sys.argv[1]
axes = pd.concat([pd.read_csv("results/2026-12-15-axes-effect/axes.csv"),
                  pd.read_csv("results/2026-12-15-prevalence/axes.csv")], ignore_index=True)
axes = axes[axes.network_id.isin(RELATION)].drop_duplicates(["network_id", "t"])
axes["r1"] = [float(o.split(";")[0]) / float(m.split(";")[0]) for o, m in zip(axes.lambda_obs, axes.lambda_null_median)]
tri = pd.read_csv(f"{out}/triangles.csv")
df = axes.merge(tri[["network_id", "t", "l", "triangles", "triangle_sign_mean", "triangle_sign_null"]],
                on=["network_id", "t"], how="left")
df["c"] = 2 * df["l"] / df["n"]
df["delta_tri"] = df["triangle_sign_mean"] - df["triangle_sign_null"]
df["a_tri"] = np.sign(df["delta_tri"]) * np.abs(df["delta_tri"]) ** (1 / 3)
df["snr_tri"] = df["c"] * df["a_tri"].clip(lower=0) ** 2
df["has_axis"] = df["axes"] >= 1
df.to_csv(f"{out}/features_by_period.csv", index=False)

rows = []
for net, g in df.groupby("network_id"):
    informative = g[g.null_free_edges >= 0.4]
    rows.append({
        "network": net,
        "relation": RELATION[net],
        "politics": net in DOMAIN_POLITICS,
        "periods": len(g),
        "n": g["n"].median(),
        "c": g["c"].median(),
        "free": g["null_free_edges"].median(),
        "triangles": g["triangles"].median(),
        "delta_tri": g["delta_tri"].median(),
        "a_tri": g["a_tri"].median(),
        "snr_tri": g["snr_tri"].median(),
        "r1": g["r1"].median(),
        "axis_share": g["has_axis"].mean(),
        "has_axis": g["has_axis"].mean() >= 0.5,
        "informative": len(informative) > 0 and informative["null_free_edges"].median() >= 0.4,
    })
net = pd.DataFrame(rows).sort_values(["relation", "network"])
net.to_csv(f"{out}/features.csv", index=False)
with pd.option_context("display.width", 200):
    print(net.round(3).to_string(index=False))

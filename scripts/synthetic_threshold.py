import sys

import numpy as np
import pandas as pd

g = pd.read_csv(sys.argv[1])
g["c"] = 2 * g["l"] / g["n"]
g["snr"] = g["c"] * g["beta"] ** 2
g["detected"] = (g["lambda_z"] > 2) & (g["lambda_ratio"] >= 1.05)
g["free_bin"] = pd.cut(g["null_free_edges"], [-0.01, 0.4, 0.8, 1.0], labels=["<40%", "40-80%", ">80%"])
g["snr_bin"] = pd.cut(g["snr"], [-0.01, 0.0001, 0.5, 1, 2, 4, 100], labels=["0", "<0.5", "0.5-1", "1-2", "2-4", ">4"])

table = g.pivot_table(index="snr_bin", columns="free_bin", values="detected", aggfunc="mean", observed=False).round(2)
counts = g.pivot_table(index="snr_bin", columns="free_bin", values="detected", aggfunc="size", observed=False)
print("detection rate (z>2 and ratio>=1.05) by c*beta^2 and null freedom")
print(table.to_string())
print("\ncounts")
print(counts.to_string())


def auc(score, label):
    score, label = np.asarray(score, float), np.asarray(label, bool)
    pos, neg = score[label], score[~label]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    greater = (pos[:, None] > neg[None, :]).mean()
    ties = (pos[:, None] == neg[None, :]).mean()
    return greater + 0.5 * ties


print("\nAUC for detection")
for name, score in {
    "c*beta^2": g["snr"],
    "beta": g["beta"],
    "mean degree": g["c"],
    "null free edges": g["null_free_edges"],
    "c*beta^2 x free": g["snr"] * g["null_free_edges"],
}.items():
    print(f"  {name:20s} {auc(score, g['detected']):.3f}")
g.to_csv(sys.argv[2], index=False)

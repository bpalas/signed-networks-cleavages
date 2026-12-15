import sys

import numpy as np
import pandas as pd

out = sys.argv[1]
f = pd.read_csv(f"{out}/features.csv")
data = f[f.informative & (f.relation != "correlation_market_removed")].copy()
data["log_n"] = np.log10(data["n"])
data["group_relation"] = data["relation"].isin(["alignment", "sentiment"]).astype(float)
y = data["has_axis"].to_numpy()
print(f"{len(data)} informative networks, {int(y.sum())} with axis (FF49 excluded as construction artifact)\n")


def auc(score, label):
    score, label = np.asarray(score, float), np.asarray(label, bool)
    pos, neg = score[label], score[~label]
    return (pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()


print("single-predictor AUC")
for name in ["delta_tri", "a_tri", "snr_tri", "c", "free", "log_n", "group_relation"]:
    a = auc(data[name], y)
    print(f"  {name:15s} {max(a, 1 - a):.3f}{' (lower = axis)' if a < 0.5 else ''}")


def fit_logistic(X, y, ridge=0.1, steps=50):
    X = np.column_stack([np.ones(len(X)), X])
    w = np.zeros(X.shape[1])
    for _ in range(steps):
        p = 1 / (1 + np.exp(-X @ w))
        grad = X.T @ (p - y) + ridge * np.r_[0, w[1:]]
        hess = X.T @ (X * (p * (1 - p))[:, None]) + ridge * np.diag(np.r_[0, np.ones(len(w) - 1)])
        w -= np.linalg.solve(hess, grad)
    return w


def loo(columns):
    X = data[columns].to_numpy(float)
    mu, sd = X.mean(0), X.std(0)
    X = (X - mu) / sd
    preds = np.empty(len(y))
    for i in range(len(y)):
        keep = np.arange(len(y)) != i
        w = fit_logistic(X[keep], y[keep].astype(float))
        preds[i] = 1 / (1 + np.exp(-(w[0] + X[i] @ w[1:])))
    w = fit_logistic(X, y.astype(float))
    return preds, w


print("\nleave-one-out logistic (standardized, ridge 0.1)")
results = {}
for cols in (["delta_tri"], ["delta_tri", "log_n"], ["group_relation"], ["delta_tri", "log_n", "group_relation"],
             ["c", "free"]):
    preds, w = loo(cols)
    results["+".join(cols)] = preds
    acc = ((preds > 0.5) == y).mean()
    print(f"  {'+'.join(cols):35s} AUC {auc(preds, y):.3f}  accuracy {acc:.2f}  coef {np.round(w[1:], 2)}")

data["p_axis_delta_logn"] = results["delta_tri+log_n"]
cols = ["network", "relation", "n", "delta_tri", "has_axis", "p_axis_delta_logn"]
print("\npredictions (delta_tri + log_n, leave-one-out)")
print(data.sort_values("p_axis_delta_logn", ascending=False)[cols].round(3).to_string(index=False))
data.to_csv(f"{out}/model.csv", index=False)

"""Audit public Fraxanet et al. figure data. Never execute embedded JavaScript."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from signed_roles.sources import fetch

REV = "3aa2669aa47c887477b03f7c1227f409d32ec1f4"
BASE = f"https://raw.githubusercontent.com/emmafrax/emmafrax.github.io/{REV}"
OUT = Path(__file__).resolve().parents[1] / "docs" / "research"
LEVELS = {"General Tag": 19, "Topic": 79, "Subtopic": 121}


def traces(name):
    page = fetch(
        f"{BASE}/{name}.html",
        "fraxanet",
        f"{name}.html",
        "Fraxanet et al. (2024), public interactive figures, DOI 10.1093/pnasnexus/pgae276",
    )
    call = page.read_text().rsplit("Plotly.newPlot(", 1)[1]
    return json.JSONDecoder().raw_decode(call[call.index("[") :])[0]


def points(data, x, y):
    rows = []
    for d in data:
        if d.get("mode") != "markers":
            continue
        if f"{x}=%{{x}}" not in d["hovertemplate"] or f"{y}=%{{y}}" not in d["hovertemplate"]:
            raise ValueError("Unexpected axis labels")
        for name, a, b, v in zip(d["customdata"], d["x"], d["y"], d["marker"]["size"], strict=True):
            rows.append({"level": d["name"], "label": name[0], x: a, y: b, "votes": v})
    frame = pd.DataFrame(rows)
    if frame.duplicated(["level", "label"]).any() or not (frame.votes > 0).all():
        raise ValueError("Ambiguous category or missing volume")
    return frame


def derstandard():
    a = points(traces("scatter"), "SAIr", "prop_neg")
    b = points(traces("scatter_dc"), "norm_coh", "norm_div")
    frame = a.merge(b, on=["level", "label", "votes"], how="outer", validate="1:1")
    if frame.isna().any().any() or frame.groupby("level").size().to_dict() != LEVELS:
        raise ValueError("Figure coverage mismatch")
    return frame


def birdwatch():
    data = traces("BW1")
    names = {
        "$SAI_{R(t)}$": "alignment",
        "Normalized Divisiveness": "divisiveness",
        "Normalized Cohesiveness": "cohesiveness",
    }
    series = {
        names[d["name"]]: pd.Series(d["y"], index=pd.to_datetime(d["x"]))
        for d in data
        if d["name"] in names
    }
    frame = pd.DataFrame(series).sort_index()
    if frame.shape != (32, 3) or frame.isna().any().any() or not frame.index.is_unique:
        raise ValueError("Unexpected Birdwatch series")
    return frame


def summarize(frame):
    x, y = rankdata(frame.SAIr), rankdata(frame.prop_neg)
    design = np.column_stack([np.ones(len(frame)), rankdata(frame.votes)])

    def residual(z):
        return z - design @ np.linalg.lstsq(design, z, rcond=None)[0]

    k = int(np.ceil(len(x) / 4))
    common = len(set(np.argsort(x)[-k:]) & set(np.argsort(y)[-k:]))
    i, j = np.triu_indices(len(frame), 1)
    neg = frame.prop_neg.to_numpy()
    vol = frame.votes.to_numpy()
    match = (abs(neg[i] - neg[j]) <= 0.01) & (
        np.maximum(vol[i], vol[j]) <= 2 * np.minimum(vol[i], vol[j])
    )
    gaps = abs(frame.SAIr.to_numpy()[i] - frame.SAIr.to_numpy()[j])[match]
    return {
        "n": len(frame),
        "rho": spearmanr(x, y).statistic,
        "partial_volume": np.corrcoef(residual(x), residual(y))[0, 1],
        "top_k": k,
        "both": common,
        "expected": k * k / len(frame),
        "matched_pairs": len(gaps),
        "median_gap": np.median(gaps) if gaps.size else np.nan,
    }


if __name__ == "__main__":
    ds = derstandard()
    bw = birdwatch()
    summary = pd.DataFrame([{"level": k, **summarize(ds[ds.level == k])} for k in LEVELS])
    summary.to_csv(OUT / "fraxanet-levels.csv", index=False, float_format="%.6f")
    print(summary.to_string(index=False))
    print(bw.describe())
    print(bw.idxmin(), bw.idxmax())

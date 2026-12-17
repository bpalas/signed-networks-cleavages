"""Summary of julia/supra.jl outputs: one table per network and coupling."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd


def effective_layers(mass: pd.Series) -> float:
    p = mass / mass.sum()
    p = p[p > 0]
    return float(np.exp(-(p * np.log(p)).sum()))


def oriented_accuracy(side: pd.Series, truth: pd.Series) -> float:
    hit = (np.sign(side) == truth).mean()
    return max(hit, 1 - hit)


def summarize(stem: Path, truth_path: Path | None) -> pd.DataFrame:
    layers = pd.read_csv(f"{stem}.csv")
    transitions = pd.read_csv(f"{stem}-transitions.csv")
    out = layers.groupby("omega").agg(
        frustration=("frustration", "mean"),
        frustration_layer=("frustration_layer", "mean"),
        concordance=("concordance", "mean"),
        concordance_layer=("concordance_layer", "mean"),
    )
    out.insert(0, "layers_eff", layers.groupby("omega").mass.apply(effective_layers))
    out["flip_median"] = transitions.groupby("omega").flip.median()
    out["flip_layer_median"] = transitions.groupby("omega").flip_layer.median()
    if truth_path is not None:
        copies = pd.read_csv(f"{stem}-copies.csv")
        truth = pd.read_parquet(truth_path)[["node", "t", "block"]]
        scored = copies.merge(truth, on=["node", "t"])
        scored = scored[scored.block != 0]
        out["accuracy"] = scored.groupby("omega").apply(
            lambda g: oriented_accuracy(g.supra, g.block)
        )
        layer = scored[scored.omega == scored.omega.min()]
        out["accuracy_layer_matched"] = (
            layer.groupby("t").apply(lambda g: oriented_accuracy(g.layer, g.block)).mean()
        )
    return out


if __name__ == "__main__":
    stem = Path(sys.argv[1])
    truth = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    print(summarize(stem, truth).round(3).to_string())

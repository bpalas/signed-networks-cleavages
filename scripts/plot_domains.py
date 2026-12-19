"""Compare held-category prediction to two controls. Requires Matplotlib."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def main():
    with (ROOT / "domain-layers.csv").open() as f:
        rows = [x for x in csv.DictReader(f) if x["panel"] == "full"]
    with (ROOT / "rate-baseline.csv").open() as f:
        rates = list(csv.DictReader(f))
    panels = [("SCOTUS", "Corte Suprema"), ("UN", "ONU"), ("MovieLens", "MovieLens")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    fig.subplots_adjust(top=0.70, bottom=0.24, left=0.16, right=0.95, wspace=0.13)
    for ax, data, field, title in zip(
        axes,
        [rows, rates],
        ["excess", "gain"],
        ["Frente al nulo de márgenes fijos", "Frente a la frecuencia individual"],
        strict=True,
    ):
        ax.axvline(0, color="#82909a", lw=1)
        for i, (source, _) in enumerate(panels):
            values = [100 * float(x[field]) for x in data if x["source"] == source]
            mean = np.mean(values)
            ax.scatter(
                values,
                2 - i + np.linspace(-0.115, 0.115, len(values)),
                s=26,
                alpha=0.55,
                color="#4893a8",
                edgecolor="none",
            )
            ax.scatter(mean, 2 - i, marker="D", s=50, color="#172e47")
            ax.text(
                mean,
                2 - i + 0.235,
                f"{mean:+.2f}".replace(".", ","),
                ha="center",
                size=11,
                weight="bold",
            )
        ax.set_yticks([2, 1, 0], [label for _, label in panels] if ax == axes[0] else [])
        ax.set_title(title, loc="left", size=12, weight="bold")
        ax.set_ylim(-0.4, 2.65)
        ax.set_xlim(-11, 25)
        ax.set_xticks([-10, 0, 10, 20])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    fig.text(
        0.04,
        0.89,
        "¿Cuánto mejora la predicción al conocer quién coincide con quién?",
        size=16,
        weight="bold",
    )
    fig.text(
        0.04,
        0.095,
        "Ventaja en puntos de acierto balanceado. Cada punto representa una categoría y período. El rombo marca la media.",
        size=10,
    )
    fig.text(
        0.04,
        0.045,
        "Corte Suprema de EE. UU. (1995–2004), ONU (1995–2019) y MovieLens 1M (panel completo).",
        size=10,
    )
    fig.savefig(ROOT / "cross-domain.png", dpi=175)


if __name__ == "__main__":
    main()

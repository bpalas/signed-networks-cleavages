"""Plot aggregate coverage and actor concentration from the matched Chile pilot."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter


def main():
    root = Path("docs/research")
    table = pd.read_csv(root / "topic-pilot.csv").sort_values(["selection", "minimum", "masked"])
    labels = [
        f"{r.selection.upper()} {r.minimum}  ·  {'Ocultos' if r.masked else 'Visibles'}"
        for r in table.itertuples()
    ]
    fig, (left, right) = plt.subplots(
        1, 2, figsize=(12, 6.4), gridspec_kw={"width_ratios": [1.55, 1]}
    )
    fig.subplots_adjust(left=0.195, right=0.955, wspace=0.13, top=0.765, bottom=0.21)
    fig.text(
        0.037, 0.922, "¿Cuánto texto sirve para construir capas temáticas?", weight="bold", size=19
    )
    fig.text(
        0.038,
        0.86,
        "Chile v5   /   5.000 extractos   /   2014–2025   /   Mismos documentos en ocho ajustes",
        size=11,
        color="#435666",
    )
    y = np.arange(len(labels))
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=7)
        ax.set_ylim(7.65, -0.65)
        ax.grid(axis="x", color="#e0e8eb")
        ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
        for row in (1.5, 3.5, 5.5):
            ax.axhline(row, color="#d2d8dc", lw=0.7)
    left.set_yticks(y, labels)
    left.set_xlim(0, 1)
    left.barh(y, table.coverage, height=0.52, color="#bdced5", label="Con grupo asignado")
    left.barh(
        y,
        table.review_coverage,
        height=0.52,
        color="#00746e",
        label="En grupos que pasan el filtro",
    )
    left.set_title("Proporción de todos los extractos", loc="left", weight="bold", size=11, pad=12)
    for i, r in enumerate(table.itertuples()):
        left.text(r.coverage + 0.014, i, f"{100 * r.coverage:.0f} %", va="center", size=9)
    left.legend(
        frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.02, -0.26), fontsize=10
    )
    right.set_title("Peso del actor más frecuente¹", loc="left", weight="bold", size=11, pad=12)
    right.set_yticks([])
    right.set_xlim(0, min(1, max(0.55, table.median_dominance.max() + 0.14)))
    right.axvline(0.25, color="#787a78", ls="--", lw=1)
    right.scatter(table.median_dominance, y, s=52, color="#b1512b")
    for i, r in enumerate(table.itertuples()):
        right.text(
            r.median_dominance + 0.026, i, f"{100 * r.median_dominance:.1f} %", va="center", size=9
        )
    fig.text(
        0.038,
        0.04,
        "¹ Mediana por grupo. El filtro exige al menos 30 actores, presencia en tres cuatrienios y un máximo del 25 % para un solo actor.",
        size=9.7,
    )
    fig.savefig(root / "topic-pilot.png", dpi=170)


if __name__ == "__main__":
    main()

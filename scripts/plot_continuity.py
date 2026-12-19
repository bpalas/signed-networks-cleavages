"""Illustrate continuity and group-size sensitivity. Requires Matplotlib."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def main():
    with (ROOT / "axis-audit.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["titles"] == "False"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.9), gridspec_kw={"width_ratios": [1.45, 1]})
    fig.subplots_adjust(left=0.065, right=0.975, wspace=0.18, bottom=0.25, top=0.73)
    for ax in [a, b]:
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e2e8ed")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=7)
    for metric, name, color, marker in [
        ("continuous", "Posiciones", "#166d87", "o"),
        ("rank", "Rangos", "#6a5392", "s"),
        ("binary", "Bandos", "#bd4b27", "D"),
    ]:
        points = [r for r in rows if r["metric"] == metric]
        y = [float(r["continuity"]) for r in points]
        a.plot(range(4), y, label=name, color=color, lw=2.4, marker=marker)
    a.set_ylim(0, 1.05)
    a.set_xticks(range(4), ["1995 → 2000", "2000 → 2005", "2005 → 2010", "2010 → 2015"])
    a.legend(loc="lower center", frameon=False, ncol=3)
    a.set_title("Continuidad entre quinquenios", loc="left", weight="bold", pad=12)
    counts = [int(points[0]["small_before"])] + [int(r["small_after"]) for r in points]
    bars = b.bar(range(5), counts, color="#bd4b27", width=0.62)
    b.bar_label(bars, padding=4)
    b.set_xticks(range(5), [str(t) for t in range(1995, 2020, 5)])
    b.set_ylim(0, 40)
    b.set_title("Países en el grupo menor", loc="left", weight="bold", pad=12)
    fig.text(
        0.035,
        0.9,
        "ONU   /   El eje cambia menos que la división en dos bandos",
        fontsize=18,
        weight="bold",
    )
    fig.text(
        0.035,
        0.105,
        "Panel fijo de 131 países. Se estima el eje a partir de cinco temas, excluyendo derechos humanos. Los años indican el inicio de cada quinquenio.",
        fontsize=10,
    )
    fig.text(
        0.035,
        0.052,
        "La continuidad es la correlación absoluta entre posiciones, rangos o signos. El tamaño se mide después de cortar el eje en cero.",
        fontsize=10,
    )
    fig.savefig(ROOT / "axis-audit.png", dpi=175)


if __name__ == "__main__":
    main()

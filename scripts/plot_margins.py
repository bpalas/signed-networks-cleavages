"""Report the excess balanced accuracy in percentage points (optional matplotlib)."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def draw(ax, rows, labels, windows, title):
    lookup = {(int(r["year"]), r["topic"]): r for r in rows}
    grid = np.array([[100 * float(lookup[y, t]["excess"]) for y in windows] for t in labels])
    ax.imshow(grid, cmap="RdBu", vmin=-24, vmax=24, aspect="auto")
    for (i, j), x in np.ndenumerate(grid):
        row = lookup[list(windows)[j], list(labels)[i]]
        txt = (
            "—"
            if float(row["sd"]) == 0
            else ("0,0" if abs(x) < 0.05 else f"{x:+.1f}".replace(".", ","))
        )
        if float(row["holm"]) < 0.05:
            txt += "*"
        ax.text(
            j,
            i,
            txt,
            ha="center",
            va="center",
            color="white" if abs(x) > 13 else "#182939",
            fontsize=10,
        )
    ax.set_xticks(range(len(windows)), windows.values())
    ax.set_yticks(range(len(labels)), labels.values())
    ax.tick_params(length=0, pad=6, labelsize=10)
    ax.set_title(title, loc="left", pad=13, fontsize=13, weight="bold")
    for spine in ax.spines.values():
        spine.set_visible(False)


def main():
    rows = [r for r in read("margins.csv") if r["method"] == "current"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), width_ratios=(5, 3))
    fig.subplots_adjust(left=0.16, right=0.98, bottom=0.23, top=0.74, wspace=0.63)
    draw(
        axes[0],
        [r for r in rows if r["source"] == "UN"],
        {
            "hr": "Derechos humanos",
            "ec": "Desarrollo económico",
            "co": "Colonialismo",
            "me": "Conflicto palestino",
            "nu": "Armas nucleares",
            "di": "Desarme",
        },
        {y: f"{y}–{str(y + 4)[2:]}" for y in range(1995, 2020, 5)},
        "ONU  ·  Otros cinco temas",
    )
    draw(
        axes[1],
        [r for r in rows if r["source"] == "SCOTUS"] + read("judicial-holdout.csv"),
        {
            "civil_rights": "Derechos civiles",
            "criminal": "Procedimiento penal",
            "economic": "Actividad económica",
            "federalism": "Federalismo",
            "first_amendment": "Primera Enmienda",
            "judicial": "Poder judicial",
        },
        {1995: "1995–99", 2000: "2000–04", 2012: "2012–14¹"},
        "Corte Suprema de EE. UU.",
    )
    fig.text(0.025, 0.91, "¿Cuánto añade saber quién vota con quién?", fontsize=19, weight="bold")
    fig.text(
        0.025,
        0.095,
        "Acierto balanceado menos referencia con márgenes fijos, en puntos porcentuales.   * p ajustado < 0,05.   — Sin variación del control.",
        fontsize=10,
    )
    fig.text(
        0.025,
        0.04,
        "¹ Predicción con 2010–2011. Las demás columnas usan los otros temas del mismo período. Los colores comparten escala.",
        fontsize=10,
    )
    fig.savefig(ROOT / "margins.png", dpi=180)


if __name__ == "__main__":
    main()

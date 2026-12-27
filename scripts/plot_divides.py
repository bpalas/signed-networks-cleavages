"""Figures of experiment 10, from its tables. Requires Matplotlib.

python -m scripts.plot_divides
"""

import matplotlib.pyplot as plt
import pandas as pd

from scripts import divides

INK, SOFT, GRID, BAND = "#191919", "#666666", "#e6e6e6", "#f3f3f3"
SENATE, FORUM = "#257de0", "#f47230"
LIMIT = divides.LEAST_KEPT
MAIN = ("domestic", "international", "economy")  # sport and web divide too little to place them


def clean(ax):
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=SOFT, labelsize=9)


def percent(ax):
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1], ["0 %", "20 %", "40 %", "60 %", "80 %", "100 %"])


def cells(ax):
    """The four cells: a band where the strength is stable and a line above which the sides are."""
    ax.axvspan(LIMIT, 1 / LIMIT, color=BAND, zorder=0)
    ax.axhline(LIMIT, color=SOFT, lw=0.8, zorder=1)
    ax.set_xscale("log")
    ax.set_xlim(0.35, 1 / 0.35)
    ax.set_ylim(-0.02, 1.24)
    marks = (0.5, 0.67, 1, 1.5, 2)
    ax.set_xticks(marks, ["÷2", "÷1,5", "igual", "×1,5", "×2"])
    ax.minorticks_off()
    percent(ax)
    names = [(1, 1.17, "Persistencia"), (1, 0.03, "Realineamiento")]
    names += [(0.5, 1.17, "Debilitamiento"), (2, 1.17, "Activación")]
    names += [(x, 0.03, "Transformación\nconjunta") for x in (0.5, 2)]
    for x, y, text in names:
        ax.text(x, y, text, ha="center", va="center", color=SOFT, fontsize=9)
    ax.set_xlabel("Cambio de intensidad", color=INK, fontsize=10, labelpad=8)


def dots(ax, d, color, marker="o", size=38):
    firm = d.cell.isin(divides.CELLS.values())
    style = {"marker": marker, "s": size, "zorder": 3}
    ax.scatter(d.factor[~firm], d.kept[~firm], facecolor="white", edgecolor=color, lw=0.9, **style)
    ax.scatter(d.factor[firm], d.kept[firm], facecolor=color, edgecolor="white", lw=0.8, **style)


def point(ax, d, text, offset):
    row = d.iloc[0]
    ax.annotate(
        text,
        (row.factor, row.kept),
        offset,
        textcoords="offset points",
        fontsize=8.5,
        color=INK,
        va="center",
        ha="center" if abs(offset[1]) > 20 else "left" if offset[0] > 0 else "right",
        arrowprops={"arrowstyle": "-", "color": SOFT, "lw": 0.7, "shrinkB": 4},
    )


def key(ax, entries):
    """Marks and names in one row under the panel."""
    for x, face, edge, marker, text in entries:
        style = {"transform": ax.transAxes, "clip_on": False}
        ax.scatter(x, -0.2, s=38, facecolor=face, edgecolor=edge, marker=marker, lw=0.9, **style)
        ax.text(x + 0.025, -0.2, text, va="center", fontsize=9, color=INK, **style)


def matrix(senate, forum):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.4), sharey=True)
    fig.subplots_adjust(left=0.065, right=0.985, bottom=0.2, top=0.86, wspace=0.06)
    a, b = axes
    for ax in axes:
        clean(ax)
        cells(ax)
    dots(a, senate, SENATE)
    first = senate.set_index("from", drop=False)
    for year, offset in (
        (1821, (-14, 14)),
        (1823, (-14, 10)),
        (1849, (-22, -8)),
        (1895, (16, -12)),
    ):
        point(a, first.loc[[str(year)]], f"{year}–{str(year + 2)[2:]}", offset)
    near = forum.years == 1
    dots(b, forum[~near], FORUM, "D", 20)
    dots(b, forum[near], FORUM)
    pair = forum.set_index(["topic", "from", "to"]).sort_index()
    for name, topic, start, end, offset in (
        ("interna", "domestic", "2014-15", "2015-16", (20, 30)),
        ("internacional", "international", "2014-15", "2016-17", (92, -84)),
        ("interna", "domestic", "2013-14", "2015-16", (22, -36)),
    ):
        point(b, pair.loc[[(topic, start, end)]], f"{name}, {start} → {end}", offset)
    a.set_ylabel("Cuánto queda de la división", color=INK, fontsize=10)
    a.set_title("Senado de EE. UU., cada dos años, 1789–1989", loc="left", fontsize=11, pad=10)
    b.set_title("Foro DerStandard, tres temas, 2013–2022", loc="left", fontsize=11, pad=10)
    key(
        a,
        [
            (0.02, SENATE, "white", "o", "casilla segura"),
            (0.27, "white", SENATE, "o", "sin decidir"),
        ],
    )
    key(
        b,
        [
            (0.02, FORUM, "white", "o", "años seguidos"),
            (0.27, FORUM, "white", "D", "años más lejanos"),
        ],
    )
    key(b, [(0.57, "white", FORUM, "o", "sin decidir")])
    fig.savefig(divides.OUT / "matrix.png", dpi=170)
    plt.close(fig)


def losses(senate, forum, far):
    """Where the sides are lost: in weak divisions, and with the years."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    fig.subplots_adjust(left=0.065, right=0.93, bottom=0.2, top=0.88, wspace=0.1)
    for ax in (a, b):
        clean(ax)
        ax.grid(axis="y", color=GRID)
        ax.set_ylim(0, 1.1)
        percent(ax)
    for d, color, name in ((senate, SENATE, "Senado"), (forum, FORUM, "Foro")):
        a.scatter(d.strength_from, d.kept, s=14, color=color, alpha=0.3, lw=0, zorder=2)
        third = pd.qcut(d.strength_from, 3, labels=False)
        mean = d.groupby(third)[["strength_from", "kept"]].mean()
        a.plot(mean.strength_from, mean.kept, color=color, lw=2.2, marker="o", ms=8, mec="white")
        last = mean.iloc[-1]
        spot = (10, 9) if name == "Senado" else (6, -14)
        place = {"textcoords": "offset points", "color": INK, "fontsize": 10}
        a.annotate(name, (last.strength_from, last.kept), spot, **place)
        system = d.system.iloc[0]
        g = far[(far.system == system) & (far.topic == "all")].sort_values("years")
        b.plot(g.years, g.kept, color=color, lw=2.2, marker="o", ms=6, mec="white")
        g = g[g.pairs_alike >= 10]
        b.plot(g.years, g.kept_alike, color=color, lw=1.4, ls=(0, (2, 2)), zorder=3)
    b.text(8.2, 0.82, "Senado", color=INK, fontsize=10, va="center")
    b.text(8.2, 0.45, "Foro", color=INK, fontsize=10, va="center")
    b.set_xlim(0.7, 8.2)
    b.set_xticks(range(1, 9))
    a.set_xlim(0, 0.62)
    a.set_xticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], ["0", "10", "20", "30", "40", "50", "60"])
    a.set_xlabel("Intensidad en la primera fecha, en puntos", color=INK, fontsize=10, labelpad=6)
    b.set_xlabel("Años de distancia", color=INK, fontsize=10, labelpad=6)
    a.set_ylabel("Cuánto queda de la división", color=INK, fontsize=10)
    a.set_title("De un período al siguiente", loc="left", fontsize=11, pad=10)
    b.set_title("Con los años", loc="left", fontsize=11, pad=10)
    a.plot([], [], color=SOFT, lw=2.2, marker="o", ms=8, mec="white", label="media de cada tercio")
    a.scatter([], [], s=14, color=SOFT, alpha=0.5, lw=0, label="cada cambio")
    b.plot([], [], color=SOFT, lw=2.2, marker="o", ms=6, mec="white", label="todas las fechas")
    b.plot([], [], color=SOFT, lw=1.4, ls=(0, (2, 2)), label="fechas con intensidad parecida")
    for ax in (a, b):
        ax.legend(frameon=False, fontsize=9, loc="lower left", labelcolor=INK)
    fig.savefig(divides.OUT / "losses.png", dpi=170)
    plt.close(fig)


def main():
    kind = {"from": str, "to": str}
    senate = pd.read_csv(divides.OUT / "map-senate.csv", dtype=kind)
    senate = senate[(senate.kind == "change") & senate.factor.notna()]
    forum = pd.read_csv(divides.OUT / "map-derstandard.csv", dtype=kind)
    forum = forum[forum.kind == "change"]
    forum = forum.assign(years=forum.to.str[:4].astype(int) - forum["from"].str[:4].astype(int))
    matrix(senate, forum[forum.topic.isin(MAIN)])
    losses(senate, forum[forum.years == 1], pd.read_csv(divides.OUT / "distances.csv"))


if __name__ == "__main__":
    main()

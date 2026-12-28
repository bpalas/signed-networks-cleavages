"""Figures of experiment 01c from its aggregate tables."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

from scripts.derstandard_01c import DOCS, TOPICS

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
RAMP = LinearSegmentedColormap.from_list("blue", ["#f2f7fd", "#8fbdf0", "#257de0", "#0d3b73"])
NAMES = {
    "A": "A · mayoría",
    "B": "B · tendencias",
    "C": "C · eje",
    "D": "D · eje regularizado",
    "E": "E · vecinos",
    "F": "F · híbrido",
    "G": "G · comunidades",
    "H*": "H* · frustración",
}
RELATIONS = {"": "coincidencia", "-voter-author": "voto a autor"}

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.bbox": "tight",
        "font.size": 9,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": INK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "legend.frameon": False,
    }
)


def table(name):
    return pd.read_csv(DOCS / name)


def save(fig, name):
    (DOCS / "figures").mkdir(exist_ok=True)
    fig.savefig(DOCS / "figures" / name)
    plt.close(fig)


def test_rows(suffix, rule="selected", scope="common"):
    d = table(f"metrics{suffix}.csv")
    d = d[(d.split == "test") & (d.rule == rule) & (d.scope == scope)]
    return d.set_index("model").reindex([m for m in NAMES if m in set(d.model)])


def precision_plane():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6), sharex=True, sharey=True)
    for ax, (suffix, title) in zip(axes, RELATIONS.items(), strict=True):
        for rule, face, text in (("zero", "white", "umbral 0"), ("selected", BLUE, "validado")):
            d = test_rows(suffix, rule).dropna(subset=["agree_precision", "conflict_precision"])
            ax.scatter(
                100 * d.agree_precision,
                100 * d.conflict_precision,
                s=55,
                facecolor=face,
                edgecolor=BLUE,
                linewidth=1.5,
                label=text,
                zorder=3,
            )
            if rule == "selected":
                placed = []
                for model, row in d.iterrows():
                    xy = 100 * row.agree_precision, 100 * row.conflict_precision
                    near = sum(np.hypot(xy[0] - a, xy[1] - b) < 3 for a, b in placed)
                    placed.append(xy)
                    ax.annotate(
                        model,
                        xy,
                        xytext=(6, 4 - 10 * near),
                        textcoords="offset points",
                        color=INK,
                    )
        ax.axvline(70, color=MUTED, linewidth=0.8, linestyle=":")
        ax.axhline(70, color=MUTED, linewidth=0.8, linestyle=":")
        ax.set_title(title, loc="left")
        ax.set_xlabel("Precisión en acuerdos (%)")
        ax.grid(color=GRID, linewidth=0.6)
    axes[0].set_ylabel("Precisión en conflictos (%)")
    axes[0].legend(loc="lower left")
    save(fig, "precision-plane.png")


def comparison():
    fig, axes = plt.subplots(2, 1, figsize=(9, 6.4), sharex=True)
    for ax, (suffix, title) in zip(axes, RELATIONS.items(), strict=True):
        d = test_rows(suffix)
        x = np.arange(len(d))
        for shift, sign, color, text in (
            (-0.2, "agree", BLUE, "acuerdos"),
            (0.2, "conflict", ORANGE, "conflictos"),
        ):
            values = 100 * d[f"{sign}_precision"]
            error = [
                values - 100 * d[f"{sign}_precision_low"],
                100 * d[f"{sign}_precision_high"] - values,
            ]
            ax.bar(x + shift, values, 0.38, color=color, label=text)
            ax.errorbar(
                x + shift,
                values,
                np.clip(np.nan_to_num(error), 0, None),
                fmt="none",
                ecolor=INK,
                linewidth=0.8,
            )
        ax.axhline(70, color=MUTED, linewidth=0.8, linestyle=":")
        ax.set_title(f"Prueba, regla validada · {title}", loc="left")
        ax.set_ylabel("Precisión (%)")
        ax.set_ylim(0, 100)
        ax.set_xticks(x, [NAMES[m] for m in d.index], rotation=20, ha="right")
    axes[0].legend(ncols=2, loc="upper left")
    fig.tight_layout()
    save(fig, "comparison.png")


def evolution():
    d = table("temporal-results.csv")
    d = d[d.rule == "selected"]
    quarters = sorted(d.target.unique())
    fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
    series = (("B", YELLOW), ("C", BLUE), ("E", ORANGE), ("F", AQUA))
    panels = (
        ("agree_precision", "Precisión en acuerdos (%)"),
        ("conflict_precision", "Precisión en conflictos (%)"),
        ("balanced_accuracy", "Acierto balanceado (%)"),
    )
    for ax, (column, title) in zip(axes, panels, strict=True):
        for model, color in series:
            y = d[d.model == model].set_index("target")[column].reindex(quarters)
            ax.plot(range(len(quarters)), 100 * y, color=color, linewidth=2, label=NAMES[model])
        ax.set_title(title, loc="left")
        ax.grid(axis="y", color=GRID, linewidth=0.6)
    axes[0].legend(ncols=4, loc="lower left")
    ticks = [k for k, q in enumerate(quarters) if q.endswith("T1")]
    axes[-1].set_xticks(ticks, [quarters[k][:4] for k in ticks])
    fig.tight_layout()
    save(fig, "temporal.png")


def coverage():
    d = table("curves.csv")
    d = d[d.split == "test"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, sign, title in zip(
        axes, ("agree", "conflict"), ("Acuerdos", "Conflictos"), strict=True
    ):
        for model, color in (("B", YELLOW), ("C", BLUE), ("E", ORANGE), ("F", AQUA)):
            s = d[d.model == model]
            ax.plot(
                100 * s.share,
                100 * s[f"{sign}_precision"],
                color=color,
                linewidth=2,
                marker="o",
                markersize=4,
                label=NAMES[model],
            )
        ax.axhline(70, color=MUTED, linewidth=0.8, linestyle=":")
        ax.set_title(title, loc="left")
        ax.set_xlabel("Parejas evaluables retenidas (%)")
        ax.grid(axis="y", color=GRID, linewidth=0.6)
    axes[0].set_ylabel("Precisión (%)")
    axes[1].legend()
    save(fig, "precision-coverage.png")


def transfer(scope, name):
    d = table("topic-transfer.csv")
    d = d[(d.split == "test") & (d.scope == scope)].copy()
    d["source"] = d.source.where(~d.source.str.startswith("without_"), "otros cinco")
    order = TOPICS + ["otros cinco", "inland_international", "sport_web", "all", "rates_zero"]
    labels = order[:6] + ["otros cinco", "inland+intl.", "sport+web", "todos", "tendencias"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 5.2), sharey=True)
    panels = (
        ("balanced_accuracy", "Acierto balanceado"),
        ("agree_precision", "Precisión en acuerdos"),
        ("conflict_precision", "Precisión en conflictos"),
    )
    for ax, (column, title) in zip(axes, panels, strict=True):
        m = 100 * d.pivot(index="source", columns="target_topic", values=column)
        m = m.reindex(index=order, columns=TOPICS)
        ax.imshow(m, cmap=RAMP, vmin=30, vmax=90, aspect="auto")
        for (r, c), v in np.ndenumerate(m.to_numpy()):
            if np.isfinite(v):
                ax.text(
                    c, r, f"{v:.0f}", ha="center", va="center", color="white" if v > 62 else INK
                )
        ax.set_title(f"{title} (%)", loc="left")
        ax.set_xticks(range(6), TOPICS, rotation=40, ha="right")
        ax.set_xlabel("Tema objetivo")
    axes[0].set_yticks(range(len(order)), labels)
    axes[0].set_ylabel("Tema de origen")
    fig.tight_layout()
    save(fig, name)


def confusions():
    d = test_rows("")
    fig, axes = plt.subplots(2, 4, figsize=(11, 5.6))
    for ax, (model, row) in zip(axes.flat, d.iterrows(), strict=False):
        m = np.array([[row.tp, row.fn], [row.fp, row.tn]], float)
        share = m / m.sum(axis=1, keepdims=True)
        ax.imshow(share, cmap=RAMP, vmin=0, vmax=1)
        for (r, c), v in np.ndenumerate(m):
            ax.text(
                c,
                r,
                f"{v / 1e3:,.0f} mil\n{100 * share[r, c]:.0f} %".replace(",", "."),
                ha="center",
                va="center",
                color="white" if share[r, c] > 0.45 else INK,
            )
        ax.set_title(NAMES[model], loc="left")
        ax.set_xticks([0, 1], ["acuerdo", "conflicto"])
        ax.set_yticks([0, 1], ["acuerdo", "conflicto"], rotation=90, va="center")
    for ax in axes[:, 0]:
        ax.set_ylabel("Observado")
    for ax in axes[1]:
        ax.set_xlabel("Pronosticado")
    fig.tight_layout()
    save(fig, "confusion.png")


if __name__ == "__main__":
    precision_plane()
    comparison()
    coverage()
    confusions()
    if (DOCS / "temporal-results.csv").exists():
        evolution()
    if (DOCS / "topic-transfer.csv").exists():
        transfer("common", "topic-transfer.png")
        transfer("own", "topic-transfer-own.png")

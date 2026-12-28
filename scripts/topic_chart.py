"""Render the three transfer matrices from aggregate data."""

import matplotlib.pyplot as plt
import pandas as pd

from scripts.topic_transfer import OUT, YEARS

labels = [
    "Campaña",
    "DD. HH.",
    "Educación",
    "Género",
    "Gobierno",
    "Ambiente",
    "Pensiones",
    "Partidos",
    "Constitución",
    "Trabajo",
    "Tributos",
    "Salud",
    "Seguridad",
]
m = pd.read_csv(OUT / "03-matrix.csv").query("primary")
topics = sorted(m.source.unique())
fig, axes = plt.subplots(1, 3, figsize=(16, 7))
fig.subplots_adjust(left=0.09, right=0.98, top=0.80, bottom=0.24, wspace=0.08)
fig.suptitle("Chile  ·  Transferencia entre temas", fontsize=21, x=0.09, ha="left", y=0.97)
fig.text(
    0.09,
    0.88,
    "Cada fila entrena un eje. Cada columna evalúa su acierto balanceado en parejas ausentes del tema de origen. Valores en %.",
    fontsize=12,
)
for ax, y in zip(axes, YEARS):
    a = (
        m[m.year == y]
        .pivot(index="source", columns="target", values="accuracy")
        .reindex(index=topics, columns=topics)
        * 100
    )
    im = ax.imshow(a, cmap=plt.get_cmap("BrBG").with_extremes(bad="#edf0f2"), vmin=15, vmax=85)
    ax.set_title(f"{y}–{y + 3}", fontsize=15)
    ax.set_xticks(range(13), labels, rotation=60, ha="right", fontsize=9)
    ax.set_yticks(range(13), labels if ax == axes[0] else [""] * 13)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    for i, row in enumerate(a.to_numpy()):
        for j, v in enumerate(row):
            if pd.notna(v):
                ax.text(
                    j,
                    i,
                    f"{v:.0f}",
                    ha="center",
                    va="center",
                    fontsize=8,
                    color="white" if abs(v - 50) > 21 else "#14282d",
                )
fig.text(
    0.09,
    0.045,
    "Gris = mismo tema o menos de diez parejas de algún signo.  ·  Red pública de la tesis, 2014–2025.",
    fontsize=10,
)
fig.colorbar(
    im,
    cax=fig.add_axes([0.68, 0.058, 0.28, 0.017]),
    orientation="horizontal",
    ticks=[15, 30, 50, 70, 85],
)
fig.savefig(OUT / "03-transfer.png", dpi=160)

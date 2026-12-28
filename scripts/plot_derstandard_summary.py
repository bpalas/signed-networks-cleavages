"""Figure for the DerStandard summary: frozen early-2019 camps, quarter by quarter."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "research"
TOPICS = {
    "inland": "Política nacional",
    "international": "Internacional",
    "web": "Web",
    "sport": "Deporte",
}

table = pd.concat(
    [
        pd.read_csv(DOCS / "derstandard-persistence.csv"),
        pd.read_csv(DOCS / "derstandard-persistence-extra.csv"),
    ]
)
quarters = sorted(table.quarter.unique())

fig, ax = plt.subplots(figsize=(9, 4.5))
for topic, label in TOPICS.items():
    series = table[table.topic == topic].set_index("quarter").loc[quarters]
    ax.plot(range(len(quarters)), 100 * series.excess, marker="o", label=label)
ax.axhline(2, color="grey", linewidth=0.8, linestyle="--")
ax.set_ylim(bottom=0)
ax.set_xticks(
    range(len(quarters)), [q.upper().replace("Q", " T") for q in quarters], rotation=45, ha="right"
)
ax.set_ylabel("Ventaja sobre el nulo (puntos)")
ax.set_title("Bandos de enero–marzo de 2019, sin volver a estimarlos")
ax.legend(frameon=False, ncol=4)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(DOCS / "figures" / "derstandard-frozen-camps.png", dpi=160)

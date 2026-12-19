"""Optional figure generation with matplotlib."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def main():
    data = np.genfromtxt(ROOT / "recovery.csv", delimiter=",", names=True)
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    fig.subplots_adjust(top=0.74, bottom=0.23, left=0.09, right=0.97, wspace=0.18)
    for ax, error in zip(axes, [0.2, 0.3, 0.4], strict=True):
        rows = data[data["error"] == error]
        grid = np.empty((3, 3))
        for row in rows:
            grid[[0, 0.75, 1].index(row["persistence"]), int(row["shared"]) - 1] = row[
                "topics_minus_time"
            ]
        ax.imshow(grid, origin="lower", cmap="PuOr", vmin=-0.8, vmax=0.8, aspect="auto")
        for (i, j), val in np.ndenumerate(grid):
            ax.text(
                j,
                i,
                f"{val:+.2f}" if abs(val) >= 0.005 else "0.00",
                ha="center",
                va="center",
                color="white" if abs(val) > 0.43 else "#20202b",
                fontsize=12,
            )
        ax.set_xticks(range(3), ["1", "2", "3"])
        ax.set_yticks(range(3), ["0", "0,75", "1"] if ax is axes[0] else [])
        ax.set_title(f"{error:.0%} de signos invertidos", pad=10)
        ax.tick_params(length=0, pad=6)
        for spine in ax.spines.values():
            spine.set_visible(False)
    axes[0].set_ylabel("Persistencia temporal", labelpad=10)
    fig.suptitle("¿Conviene sumar temas o períodos?", y=0.96, fontsize=18, weight="bold")
    fig.text(0.53, 0.126, "Temas que comparten el eje objetivo (de tres)", ha="center", fontsize=11)
    fig.text(
        0.53,
        0.042,
        "Ventaja media en recuperación     •     morado (+) favorece temas     •     naranja (−) favorece períodos",
        ha="center",
        fontsize=10,
    )
    fig.savefig(ROOT / "recovery.png", dpi=180)


if __name__ == "__main__":
    main()

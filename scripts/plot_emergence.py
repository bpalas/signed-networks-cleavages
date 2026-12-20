"""Plot held-layer simulations and the separate UN diagnostic."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1] / "docs" / "research"


def main():
    d = pd.read_csv(ROOT / "emergence.csv").query("n==512 and h==0")
    un = pd.read_csv(ROOT / "emergence-un.csv").query("minimum==1")
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.9))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.24, top=0.74, wspace=0.29)
    fig.text(
        0.04, 0.91, "¿Cuándo se puede recuperar un eje compartido?", fontsize=19, weight="bold"
    )
    for a in axes:
        a.spines[:].set_visible(False)
        a.tick_params(length=0, pad=6)
        a.grid(axis="y", color="#e1e7ea")
        a.set_axisbelow(True)
    for ax, e in zip(axes[:2], (0.1, 0.25), strict=True):
        x = np.linspace(0, 1, 101)
        ax.set_title(
            f"Simulación  ·  {int(100 * e)} % de signos invertidos",
            loc="left",
            fontsize=11,
            weight="bold",
            pad=11,
        )
        ax.axhline(55, ls=":", color="#828282")
        ax.plot(x, 50 + 50 * (1 - 2 * e) * x**2, "--", color="#626873", label="Eje conocido")
        ax.plot(
            x,
            50 + 50 * (1 - 2 * e) * x**2 * ((3 * x - x**3) / 2) ** 2,
            color="#9286b1",
            label="Bandos locales conocidos",
        )
        for degree, color in [(6, "#006e76"), (2, "#d15a26")]:
            sub = d[(d.error == e) & (d.d == degree)]
            ax.errorbar(
                sub.q,
                100 * sub.estimate,
                yerr=196 * sub.estimate_se,
                color=color,
                lw=2,
                marker="o",
                ms=4,
                label=f"Grado medio {degree}",
            )
        ax.set(ylim=(47, 92), xlabel="Alineación con el eje común (q)")
    axes[0].set_ylabel("Acierto medio (%)")
    axes[0].legend(loc="upper left", frameon=False, fontsize=9)
    a = axes[2]
    a.set_title("ONU  ·  Covarianza entre temas", loc="left", fontsize=11, weight="bold", pad=11)
    a.plot(un.year, un.within, "o-", color="#85467b", label="Dentro del quinquenio")
    a.plot(un.year, un.observed, "o-", color="#006e76", label="Frente a 1995–1999")
    a.plot(un.year[2:], un.forecast[2:], "--", color="#626873", label="Predicción del modelo")
    a.set(xticks=un.year, ylim=(0.032, 0.095), xlabel="Año inicial del quinquenio")
    a.legend(frameon=False, fontsize=9)
    fig.text(
        0.04,
        0.055,
        "Simulación con 512 actores y 100 réplicas por punto. La línea punteada marca el 55 % de acierto. En la ONU se observan 13.833 parejas de países.",
        fontsize=10,
    )
    fig.savefig(ROOT / "emergence.png", dpi=160)


if __name__ == "__main__":
    main()

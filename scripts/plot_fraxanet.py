"""Public figure summaries and independent Birdwatch transfer. Requires Matplotlib."""

import matplotlib.pyplot as plt
import pandas as pd

from scripts.fraxanet import OUT, derstandard


def main():
    ds = derstandard().query("level=='Topic'")
    bw = pd.read_csv(OUT / "birdwatch-transfer.csv").query("design=='current'")
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5.4))
    fig.subplots_adjust(left=0.08, right=0.97, wspace=0.55, top=0.74, bottom=0.25)
    fig.text(
        0.04, 0.9, "Debates en línea   /   Alineación y transferencia", fontsize=19, weight="bold"
    )
    for ax in (a, b):
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(alpha=0.23)
        ax.tick_params(length=0, pad=5)
    a.set_title("DerStandard  ·  79 temas publicados", loc="left", weight="bold", pad=12)
    a.scatter(100 * ds.prop_neg, ds.SAIr, s=26, color="#76a9b8", alpha=0.8)
    for label, desc, dx, dy in [
        ("America", "América", 8, 6),
        ("coronavirus", "Coronavirus", 7, -14),
        ("refugees", "Refugiados", -61, -12),
        ("corruption allegations", "Corrupción", 6, 4),
    ]:
        item = ds[ds.label == label].iloc[0]
        a.scatter(100 * item.prop_neg, item.SAIr, s=44, color="#bc502c")
        a.annotate(
            desc,
            (100 * item.prop_neg, item.SAIr),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=10,
        )
    a.set_ylim(0.04, 0.36)
    a.set_xlabel("Votos negativos (%)")
    a.set_ylabel("Alineación publicada (SAIr)")
    b.set_title("Birdwatch  ·  Reconstrucción independiente", loc="left", weight="bold", pad=12)
    b.set_yticks(
        range(5),
        ["Error factual", "Falta de contexto", "Sin verificar", "Varios motivos", "No engañoso"],
    )
    b.set_ylim(4.6, -0.6)
    b.set_xlim(45, 77)
    for i, row in enumerate(bw.itertuples()):
        b.plot([100 * row.rate_only, 100 * row.score], [i, i], color="#b2cdd4", zorder=1)
        if row.movable_pairs:
            b.scatter(row.fixed_mean * 100, i, color="#bc502c", s=54, marker="D", zorder=2)
    b.scatter(100 * bw.rate_only, range(5), color="#94989b", s=45, zorder=2)
    b.scatter(100 * bw.score, range(5), color="#105a70", s=55, zorder=3)
    b.set_xlabel("Acierto balanceado en la clase reservada (%)")
    fig.text(
        0.04, 0.082, "Datos de Fraxanet et al. (2024). Cada punto es un tema.", size=10
    )
    fig.text(
        0.55, 0.082, "Frecuencia en gris, red en azul y nulo con variación en naranja.", size=10
    )
    fig.text(
        0.55, 0.038, "Enero–junio de 2021. Se excluyen tuits compartidos entre clases.", size=10
    )
    fig.savefig(OUT / "fraxanet.png", dpi=175)


if __name__ == "__main__":
    main()

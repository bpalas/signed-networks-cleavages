"""Render the five historical forecasts from the UN reliability table."""

import csv
import math
import sys
from pathlib import Path

PERIODS = {"2004": "2005–2009", "2009": "2010–2014", "2014": "2015–2019"}
MODELS = {
    "mse_mean": "Media histórica",
    "mse_base": "Base",
    "mse_concentration": "Base + concentración",
    "mse_memory": "Base + memoria",
    "mse_both": "Base + ambas",
}


def figure(rows):
    panels = {}
    for row in rows:
        origin = row["origin"]
        if origin in panels:
            raise ValueError("Duplicate forecast origin")
        errors = []
        if row["status"] == "ok":
            for column in MODELS:
                mse = float(row[column])
                if not math.isfinite(mse) or mse < 0:
                    raise ValueError("Expected finite nonnegative MSE")
                errors.append(100 * math.sqrt(mse))
        panels[origin] = int(row["test_pairs"]), errors
    if panels.keys() != PERIODS.keys():
        raise ValueError("Expected all three forecast origins")
    maximum = max((e for _, errors in panels.values() for e in errors), default=0)
    limit = max(1, math.ceil(maximum))
    out = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="480" '
            'viewBox="0 0 1100 480" role="img" aria-labelledby="title desc">'
        ),
        '<title id="title">ONU · Error al pronosticar la ventaja del eje</title>',
        (
            '<desc id="desc">Cada columna corresponde a un quinquenio de prueba. '
            "Las barras más cortas indican menor error de pronóstico.</desc>"
        ),
        '<rect width="1100" height="480" fill="#f8fafc"/>',
        '<g font-family="Arial, sans-serif" fill="#17334d">',
    ]

    def label(x, y, text, size=18, weight=400, anchor="start"):
        out.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{text}</text>'
        )

    label(24, 37, "ONU · Error al pronosticar la ventaja del eje", 28, 700)
    label(
        24,
        69,
        "Se pronostica la menor ventaja sobre las tasas individuales en dos temas excluidos.",
    )
    label(
        24, 96, "Raíz del error cuadrático medio en puntos porcentuales. Menor es mejor.", 18, 700
    )
    label(24, 154, "Modelo", 19, 700)
    for i, name in enumerate(MODELS.values()):
        label(24, 198 + 45 * i, name, 19)
    for j, (origin, title) in enumerate(PERIODS.items()):
        n, errors = panels[origin]
        x = 260 + 278 * j
        label(x + 115, 135, title, 21, 700, "middle")
        support = f"{n} pares de temas" if n != 1 else "1 par de temas"
        label(x + 115, 158, support if errors else "Sin evaluación", 16, 400, "middle")
        for i in range(len(MODELS)):
            y = 183 + 45 * i
            if not errors:
                label(x + 115, y + 15, "s/d", 18, 400, "middle")
                continue
            width = 168 * errors[i] / limit
            for length, color in ((168, "#e0e8ef"), (f"{width:.2f}", "#086452")):
                out.append(
                    f'<rect x="{x}" y="{y}" width="{length}" height="15" rx="3" fill="{color}"/>'
                )
            label(x + 238, y + 15, f"{errors[i]:.2f}".replace(".", ","), 20, 700, "end")
    label(
        24, 413, f"Todas las barras van de 0 a {limit} puntos. Solo hay tres cortes temporales.", 17
    )
    label(24, 442, "La base usa intensidad, actividad, cobertura y proporción del bando menor.", 17)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with (folder / "reliability.csv").open(encoding="utf-8") as source:
        (folder / "reliability.svg").write_text(figure(csv.DictReader(source)), encoding="utf-8")

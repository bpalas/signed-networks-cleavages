"""Draw the joint advantage over historical rates from the public SCOTUS pair table."""

import csv
import sys
from itertools import combinations
from pathlib import Path

LABELS = {
    "civil_rights": "Derechos civiles",
    "criminal": "Penal",
    "economic": "Economía",
    "federalism": "Federalismo",
    "first_amendment": "1.ª enmienda",
    "judicial": "Poder judicial",
}


def figure(rows):
    titles = {"1999": "2000–2004", "2011": "2012–2014"}
    values = {}
    for row in rows:
        key = row["origin"], row["first"], row["second"]
        if key in values:
            raise ValueError("Duplicate exclusion")
        values[key] = float(row["min_gain"]) * 100 if row["status"] == "ok" else None
    expected = {(t, a, b) for t in titles for a, b in combinations(LABELS, 2)}
    if set(values) != expected:
        raise ValueError("Expected all 30 planned exclusions")
    out = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="480" role="img" '
            'aria-labelledby="title desc">'
        ),
        '<title id="title">Ventaja del eje sobre la frecuencia individual</title>',
        (
            '<desc id="desc">Cada celda muestra la menor ventaja de los dos temas, en puntos '
            "porcentuales. Las filas y columnas siguen el mismo orden.</desc>"
        ),
        '<rect width="1100" height="480" fill="#f8fafc"/>',
        '<g font-family="Arial, sans-serif">',
    ]

    def label(x, y, text, size=16, color="#17334d", anchor="start", weight=400):
        out.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{text}</text>'
        )

    label(24, 36, "¿En qué pares de temas gana el eje histórico?", 26, weight=700)
    label(
        24,
        65,
        "Menor ventaja sobre las tasas individuales en los dos temas excluidos, en puntos de acierto balanceado.",
    )
    for col, (origin, title) in enumerate(titles.items()):
        x0 = 184 + col * 535
        label(x0, 105, title, 22, weight=700)
        for i, (topic, name) in enumerate(LABELS.items()):
            y = 150 + 44 * i
            label(x0 - 10, y + 27, f"{i + 1}  {name}", anchor="end")
            label(x0 + 28 + 57 * i, 140, str(i + 1), anchor="middle", weight=700)
            for j, other in enumerate(LABELS):
                if j == i:
                    continue
                v = values[(origin, *sorted([topic, other]))]
                x = x0 + j * 57
                bg, fg, text = "#e5eaf0", "#17334d", "s/d"
                if v is not None:
                    text = f"{v:.1f}".replace(".", ",") if abs(v) >= 0.05 else "0,0"
                    if v >= 10:
                        bg, fg = "#086452", "white"
                    elif v > 0:
                        bg = "#abe2d2"
                    elif v < 0:
                        bg = "#ffd6bf"
                out.append(f'<rect x="{x}" y="{y}" width="54" height="41" rx="4" fill="{bg}"/>')
                label(x + 27, y + 27, text, 16, fg, "middle", 600)
    label(
        24,
        441,
        "Verde desde 10 puntos, verde claro para ganancias menores, gris para empates o sin datos (s/d), naranja para pérdidas.",
        15,
    )
    label(
        24,
        464,
        "Cada par aparece dos veces por simetría. Los 15 pares de cada período comparten casos y jueces.",
        15,
    )
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with (folder / "pairs.csv").open(encoding="utf-8") as source:
        (folder / "transfer.svg").write_text(figure(csv.DictReader(source)), encoding="utf-8")

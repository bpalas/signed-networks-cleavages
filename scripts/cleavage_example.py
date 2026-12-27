"""Exact four-actor counterexample. Generate the figure from signed edges only."""

from itertools import combinations
from pathlib import Path

import numpy as np

from scripts.memory_audit import ba

A = (1, 1, -1, -1)
B = (1, -1, 1, -1)
CASES = {
    "Clivaje persistente": (A, A, A, A),
    "Conflictos cruzados": (A, B, A, B),
    "Realineamiento": (A, A, B, B),
}
PAIRS = list(combinations(range(4), 2))
OUT = Path(__file__).resolve().parents[1] / "docs/research/cleavage-example.svg"


def signs(camps):
    return np.array([camps[i] * camps[j] for i, j in PAIRS])


def profile(layers):
    """Cross-topic within time and cross-time within topic, averaged separately."""
    x, y, z, w = map(signs, layers)
    return (ba(x, y) + ba(z, w)) / 2, (ba(x, z) + ba(y, w)) / 2


def render():
    ink, teal, red = "#132c45", "#006e62", "#b24b39"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="616" viewBox="0 0 1080 616">',
        "<title>Igual polarización por red, tres estructuras distintas</title>",
        "<desc>Cuatro actores forman dos bandos. Cambiamos los bandos entre temas o entre períodos manteniendo la intensidad.</desc>",
        '<rect width="1080" height="616" fill="#fafbf9"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#132c45">',
    ]

    def label(x, y, s, size=16, anchor="middle", weight=400, color=ink):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{s}</text>'
        )

    label(29, 44, "La misma polarización puede ocultar tres estructuras", 28, "start", 700)
    label(
        30,
        77,
        "En cada red hay dos acuerdos y cuatro conflictos. Los actores son siempre los mismos.",
        17,
        "start",
    )
    for x, t in [(371, "Primer período"), (659, "Segundo período"), (932, "Acierto balanceado")]:
        label(x, 123, t, 18, weight=700)
    for x in (306, 436, 594, 724):
        label(x, 151, "Tema 1" if x in (306, 594) else "Tema 2", 15)
    label(863, 151, "Entre temas", 15)
    label(1000, 151, "Entre fechas", 15)
    for r, (title, layers) in enumerate(CASES.items()):
        y = 224 + r * 131
        svg.append(f'<path d="M 30 {y - 61} H 1050" stroke="#cad7dc"/>')
        label(28, y + 5, title, 17, "start", 700)
        for x, camps in zip((306, 436, 594, 724), layers, strict=True):
            points = [(x - 35, y - 31), (x + 35, y - 31), (x - 35, y + 31), (x + 35, y + 31)]
            for (i, j), s in zip(PAIRS, signs(camps), strict=True):
                p, q = points[i], points[j]
                style = (
                    f'stroke="{teal}" stroke-width="4"'
                    if s > 0
                    else f'stroke="{red}" stroke-width="2" stroke-dasharray="4 4"'
                )
                svg.append(f'<path d="M {p[0]} {p[1]} L {q[0]} {q[1]}" {style}/>')
            for name, (k, v) in zip("ABCD", points, strict=True):
                svg.append(f'<circle cx="{k}" cy="{v}" r="14" fill="white" stroke="#8193a3"/>')
                label(k, v + 5, name, 14, weight=700)
        for x, val in zip((863, 1000), profile(layers), strict=True):
            label(x, y + 7, f"{100 * val:.0f} %", 23, weight=700, color=teal if val > 0.5 else red)
    label(
        29,
        586,
        "Línea continua = acuerdo     ·     Línea discontinua = conflicto     ·     Ejemplo matemático con datos sintéticos",
        15,
        "start",
    )
    return "\n".join([*svg, "</g></svg>", ""])


if __name__ == "__main__":
    OUT.write_text(render())

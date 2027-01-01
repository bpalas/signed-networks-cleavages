"""Estudio 16. Recambio de posiciones y transferencia en agregados públicos de DerStandard."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.un_transfer import holm

DOCS = ROOT / "docs" / "research"
QUARTERS = [f"{y}q{q}" for y in (2019, 2020, 2021) for q in range(1, 5)][1:]
PAIRS = ("inland+international", "sport+web")
SECTIONS = {
    "diestandard",
    "diskurs",
    "etat",
    "gesundheit",
    "immobilien",
    "inland",
    "international",
    "karriere",
    "kultur",
    "lifestyle",
    "panorama",
    "sport",
    "video",
    "web",
    "wirtschaft",
    "wissenschaft",
}


def pair_bounds(voters, overlap):
    """Cotas de discordancia de parejas al desconocer el número exacto de clasificados."""
    if not 0.5 <= overlap <= 1 or not 2 <= voters < 1_000_000 or int(voters) != voters:
        raise ValueError("Panel o concordancia no válidos")
    # Cifras enteras para admitir los dos extremos de un redondeo a seis decimales.
    n = np.arange(2, int(voters) + 1, dtype=np.int64)
    escala = 1_000_000
    distancia = escala - round(escala * overlap)
    k = (distancia * n + escala // 2) // escala
    ok = (2 * k <= n) & (2 * abs(k * escala - distancia * n) <= n)
    n, k = n[ok], k[ok]
    if not len(n):
        raise ValueError("Ningún denominador compatible con la concordancia publicada")
    q = 2 * k * (n - k) / (n * (n - 1))
    return n.min(), n.max(), q.min(), q.max()


def transfer(data):
    """Una fila por partición y trimestre, con una familia conjunta de 22 contrastes."""
    keys = ["quarter", "pair", "topic"]
    expected = {(q, p, t) for q in QUARTERS for p in PAIRS for t in p.split("+")}
    if len(data) != len(expected) or set(data[keys].itertuples(index=False, name=None)) != expected:
        raise ValueError("Se requieren los dos pares completos de 2019 T2 a 2021 T4")
    shared = ["voters", "camp_overlap", "halves_within", "halves_across"]
    values = data[shared[1:] + ["score", "rate_score", "null", "p"]]
    if not ((values >= 0) & (values <= 1)).all().all():
        raise ValueError("Puntuaciones fuera de rango o ausentes")
    rows = []
    for (quarter, pair), group in data.groupby(["quarter", "pair"], sort=True):
        if len(group[shared].drop_duplicates()) != 1:
            raise ValueError("Una partición debe tener el mismo panel en ambos temas")
        row = group.iloc[0]
        nmin, nmax, low, high = pair_bounds(row.voters, row.camp_overlap)
        rows.append(
            {
                "quarter": quarter,
                "pair": pair,
                "voters": row.voters,
                "classified_min": nmin,
                "classified_max": nmax,
                "distance": 1 - row.camp_overlap,
                "pair_distance_min": low,
                "pair_distance_max": high,
                "split_gap": row.halves_within - row.halves_across,
                "min_vs_null": (group.score - group.null).min(),
                "min_vs_rate": (group.score - group.rate_score).min(),
                "p_joint": group.p.max(),
            }
        )
    result = pd.DataFrame(rows)
    result["holm22"] = holm(result.p_joint.to_numpy())
    # Los CSV originales publican seis decimales.
    result["both_pass"] = (
        (result.holm22 <= 0.05)
        & (result.min_vs_null.round(6) >= 0.02)
        & (result.min_vs_rate.round(6) > 0)
    )
    return result


def direct(data):
    """Separar la retirada de una sección de la comparación temporal entre votantes."""
    if set(data.section) != SECTIONS or len(data) != len(SECTIONS):
        raise ValueError("Se requieren las 16 secciones originales")
    moved = data[["moved", "moved_volume"]]
    ratings = data[["rates_without", "rates_chance", "rates_future"]]
    if not ((moved >= 0) & (moved <= 0.5)).all().all() or not np.isfinite(ratings).all().all():
        raise ValueError("Valores de alineación o recambio no válidos")
    return (
        data[["section", "moved", "moved_volume", "rates_future"]]
        .assign(
            excess_move=data.moved - data.moved_volume,
            above_draws=data.rates_without - data.rates_chance,
            both_positive=(data.rates_without > data.rates_chance) & (data.rates_future > 0),
        )
        .sort_values("section")
    )


def run(output):
    panels = []
    for suffix in ("", "-extra"):
        source = pd.read_csv(DOCS / f"derstandard-persistence{suffix}.csv")
        panels.append(source[source.quarter.isin(QUARTERS)])
    pairs = transfer(pd.concat(panels, ignore_index=True))
    votes = direct(pd.read_csv(DOCS / "derstandard-align-rates-sections.csv"))
    output.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(output / "forum.csv", index=False, float_format="%.6f")
    votes.to_csv(output / "forum-direct.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    run(parser.parse_args().output)

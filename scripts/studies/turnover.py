"""Estudio 15B. Recuperación de una división conocida con las máscaras de SCDB."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_RAW
from signed_roles.sources import sha256
from signed_roles.turnover import cambios, diagnostico, exceso

from scripts.studies import cleavage_pilot as pilot

OBJETIVOS = ("civil_rights", "criminal")
AJUSTE = tuple(t for t in pilot.AREAS if t not in OBJETIVOS)
SEMILLA = 15021
CONDICIONES = [
    *(("recambio", s, k) for s in (0.35, 0.65, 0.90) for k in range(5)),
    ("sin_senal", 0.0, None),
    ("tasas", None, None),
    ("caida", 0.90, 0),
    ("bloques", 0.65, 0),
    ("cruce", 0.90, None),
    ("mezcla", 0.90, None),
]


def panel(votos):
    """Solo las áreas de ajuste en el primer período pueden seleccionar a los actores."""
    pilot.validate(votos)
    data = votos.dropna(subset=["choice"])
    previo = data[data.year.between(1995, 1999)]
    actores = pd.Index(
        sorted(set.intersection(*(set(previo[previo.topic == t].actor) for t in AJUSTE)))
    )
    if len(actores) != 9:
        raise ValueError("Este diseño fija un panel de nueve personas.")
    tablas = {}
    for t in (*AJUSTE, *OBJETIVOS):
        for periodo in (0,) if t in AJUSTE else (0, 1):
            inicio = 1995 + 5 * periodo
            parte = data[data.year.between(inicio, inicio + 4) & (data.topic == t)]
            x = pilot.matrix(parte, actores)
            ok = (x == 1).any(0) & (x == -1).any(0) & (np.isfinite(x).sum(0) >= 3)
            if not ok.any():
                raise ValueError("Falta una capa de SCDB.")
            tablas[t, periodo] = x[:, ok]
    return tablas


def cargar():
    datos = pilot.supreme_court(1995, 2004)
    if sha256(DATA_RAW / "vote_layers" / pilot.SCDB) != pilot.DIGEST:
        raise ValueError("Versión de SCDB distinta de la del piloto 11.")
    return panel(datos[datos.topic.isin(pilot.AREAS)])


def medir(matrices):
    entrenamiento = np.mean([matrices[t, 0] for t in AJUSTE], axis=0)
    prueba = {(t, p): matrices[t, p] for p in (0, 1) for t in OBJETIVOS}
    return diagnostico(entrenamiento, prueba)


def generar(tablas, escenario, s, k, rng):
    """Simular disenso por caso sin leer la identidad de quienes disintieron."""
    orden = rng.permutation(9)
    base = np.ones(9, dtype=int)
    base[orden[1::2]] = -1
    alterna = base.copy()
    alterna[orden[:4]] *= -1
    futuro = base.copy()
    futuro[orden[: k or 0]] *= -1
    tasas = rng.normal(size=(9, 1))
    salida = {}
    for (t, p), x in tablas.items():
        m = x.shape[1]
        bloques = np.arange(m) // (3 if escenario == "bloques" else 1)
        aleatorio = rng.random((12, m))[:, bloques]
        if escenario == "tasas":
            prioridad = tasas + rng.normal(size=x.shape)
        else:
            fuerza = 0.35 if escenario == "caida" and p else s
            eje = np.broadcast_to((futuro if p else base)[:, None], x.shape)
            if escenario == "cruce" and t == OBJETIVOS[1]:
                eje = alterna[:, None]
            if escenario == "mezcla":
                eje = np.where(aleatorio[9] < (0.2 if p else 0.8), base[:, None], alterna[:, None])
            elegido = np.where(aleatorio[10] < 0.5, 1, -1)
            prioridad = aleatorio[:9] + ((aleatorio[11] < fuerza) & (eje != elegido))
        mascara = np.isfinite(x)
        rango = np.argsort(np.argsort(np.where(mascara, prioridad, np.inf), axis=0), axis=0)
        salida[t, p] = np.where(mascara, np.where(rango < (x == -1).sum(0), -1, 1), np.nan)
    return salida, base


def wilson(exitos, n):
    z = 1.959963984540054
    p = exitos / n
    c = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    h = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return max(0.0, c - h), min(1.0, c + h)


def resumen(filas):
    n = len(filas)
    radios = np.array([r["radio"] for r in filas])
    met = {
        e: sum(r["estado"] == e for r in filas)
        for e in ("compatible", "contradicción", "indeterminado")
    }
    met["cobertura_radio"] = np.isfinite(radios).sum()
    met["coseno_050"] = sum(r["coseno_min"] >= 0.5 for r in filas)
    met["ajuste_disponible"] = sum(r["estimado"] for r in filas)
    if "recuperado" in filas[0]:
        met["recupera_ajuste"] = sum(r["recuperado"] for r in filas)
    met.update({f"hasta_{j}": (radios <= j).sum() for j in range(5)})
    if met["hasta_0"] != met["compatible"]:
        raise ValueError("El radio cero debe reproducir la regla estricta.")
    for nombre, exitos in met.items():
        lo, hi = wilson(exitos, n)
        yield {
            "medida": nombre,
            "exitos": exitos,
            "total": n,
            "tasa": exitos / n,
            "inferior": lo,
            "superior": hi,
        }


def calibrar(tablas, reps):
    for i, (escenario, s, k) in enumerate(CONDICIONES):
        filas = []
        rng = np.random.default_rng([SEMILLA, i])
        for _ in range(reps):
            x, base = generar(tablas, escenario, s, k, rng)
            z, r, _ = medir({clave: exceso(tabla) for clave, tabla in x.items()})
            r["estimado"] = z is not None
            if escenario not in ("sin_senal", "tasas"):
                r["recuperado"] = z is not None and cambios(z, base)[0] == 0
            filas.append(r)
        for row in resumen(filas):
            yield dict(escenario=escenario, fuerza=s, cambios=k, **row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path)
    parser.add_argument("--reps", type=int, default=400)
    args = parser.parse_args()
    if args.reps <= 0:
        parser.error("Se requiere al menos una réplica.")
    frame = pd.DataFrame(calibrar(cargar(), args.reps))
    args.directorio.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.directorio / "15b.csv", index=False, float_format="%.6f")
    print(frame[frame.medida == "compatible"].to_string(index=False))


if __name__ == "__main__":
    main()

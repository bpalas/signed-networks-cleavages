"""Estudio 15A. Reproduce los cinco ejemplos y el nulo exacto de una capa sintética."""

import argparse
import csv
from collections import Counter
from itertools import product
from pathlib import Path

import numpy as np
from signed_roles.cleavage import estimar, evaluar, evaluar_capa


def acuerdos(votos):
    """Fracción de coincidencias entre cada par de actores, con una decisión por fila."""
    x = np.asarray(votos)
    return (1 + x.T @ x / len(x)) / 2


def tablas_compatibles(opciones):
    # Las columnas son actores. El orden distingue las seis decisiones.
    for filas in product(opciones, repeat=6):
        tabla = np.asarray(filas)
        if not tabla.sum(axis=0).any():
            yield tabla


def reproducir():
    a = np.array([1, 1, -1, -1])
    b = np.array([1, -1, 1, -1])
    # La simetría del nulo 2 contra 2 da un compañero entre tres para cada actor.
    # Ajustar una sola vez, antes de construir las seis decisiones de evaluación.
    z = estimar(acuerdos([a, a, -a, -a]) - 1 / 3)
    if z is None:
        raise RuntimeError("La partición de ajuste debe quedar identificada.")

    opciones = np.array([x for x in product((-1, 1), repeat=4) if sum(x) == 0])
    nulo = np.stack([acuerdos(x) for x in tablas_compatibles(opciones)])
    referencia = nulo.mean(axis=0)
    fija = acuerdos([a, -a, a, -a, a, -a]) - referencia
    cruzada = acuerdos([b, -b, b, -b, b, -b]) - referencia
    neutra = acuerdos(opciones) - referencia
    celdas = [("X", 1), ("Y", 1), ("X", 2), ("Y", 2)]
    historias = {
        "persistente": (fija, fija, fija, fija),
        "cruce_tematico": (fija, cruzada, fija, cruzada),
        "cambio_temporal": (fija, fija, cruzada, cruzada),
        "una_capa_distinta": (fija, fija, fija, cruzada),
        "una_capa_sin_senal": (fija, fija, fija, neutra),
    }
    resultados = []
    for nombre, matrices in historias.items():
        salida = evaluar(z, dict(zip(celdas, matrices, strict=True)))
        resultados.append((nombre, f"{salida['margen']:.6f}", salida["estado"]))

    # Una capa, con z fijado. Los empates entran en la cola superior.
    # Los márgenes de estas tablas están separados por múltiplos de 1/6.
    conteos = Counter(round(evaluar_capa(z, d)["margen"], 12) for d in nulo - referencia)
    cola = 0
    distribucion = []
    for margen, frecuencia in sorted(conteos.items(), reverse=True):
        cola += frecuencia
        distribucion.append((f"{margen:.6f}", frecuencia, cola))
    return resultados, distribucion


def guardar(directorio):
    resultados, distribucion = reproducir()
    directorio.mkdir(parents=True, exist_ok=True)
    for nombre, campos, filas in (
        ("synthetic-results.csv", ("escenario", "margen", "estado"), resultados),
        ("single-layer-null.csv", ("margen", "tablas", "cola_superior"), distribucion),
    ):
        with (directorio / nombre).open("w", encoding="utf-8", newline="") as archivo:
            salida = csv.writer(archivo, lineterminator="\n")
            salida.writerow(campos)
            salida.writerows(filas)
        print(f"{nombre} · {len(filas)} filas")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path)
    guardar(parser.parse_args().directorio)

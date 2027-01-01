"""15C. Contraste exploratorio de la regla estricta con dos disputas de la Corte."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.division import block, compare, layer
from signed_roles.turnover import cambios, diagnostico, exceso

from scripts.margin_transfer import path
from scripts.studies.turnover import OBJETIVOS, cargar, medir, resumen

SEMILLA = 15022


def fijo(x, seed, posiciones=1000):
    """Centrado por márgenes de juez y caso. No se usa la trayectoria como muestra iid."""
    i, j = np.triu_indices(len(x), 1)
    vistos = np.isfinite(x).astype(float)
    total = (vistos @ vistos.T)[i, j]

    def estadistico(tabla):
        y = np.nan_to_num(tabla)
        return (y @ y.T)[i, j]

    muestras, indice = path(np.zeros((len(i), 1)), x, seed, size=posiciones, statistic=estadistico)
    # (1+producto)/2 es el indicador de acuerdo para parejas observadas.
    exceso_par = (muestras[indice] - muestras.mean(axis=0)) / 2
    matriz = np.full((len(x), len(x)), np.nan)
    matriz[i, j] = matriz[j, i] = np.divide(
        exceso_par,
        total,
        out=np.full_like(total, np.nan),
        where=(total > 0) & (np.ptp(muestras, axis=0) > 0),
    )
    return matriz


def bootstrap(tablas, z, replicas):
    rng = np.random.default_rng(SEMILLA)
    filas = []
    for _ in range(replicas):
        muestras = {
            key: exceso(x[:, rng.integers(x.shape[1], size=x.shape[1])])
            for key, x in tablas.items()
        }
        w, fila, _ = medir(muestras)
        fila["estimado"] = w is not None
        fila["mismo_ajuste"] = w is not None and z is not None and cambios(w, z)[0] == 0
        filas.append(fila)
    # Sobre remuestras solo interesan las frecuencias de estabilidad del procedimiento.
    cuentas = [{k: r[k] for k in ("medida", "exitos", "total", "tasa")} for r in resumen(filas)]
    igual = sum(f["mismo_ajuste"] for f in filas)
    cuentas.append(
        {"medida": "mismo_ajuste", "exitos": igual, "total": replicas, "tasa": igual / replicas}
    )
    return cuentas


def estudio14(tablas, rep):
    rng = np.random.default_rng([SEMILLA, 14, rep])
    capas = {k: layer(block(x, rng)) for k, x in tablas.items() if k[0] in OBJETIVOS}
    for a, b in combinations(capas, 2):
        if a[0] != b[0] and a[1] != b[1]:
            continue
        c = compare(capas[a], capas[b])
        yield {
            "rep": rep,
            "area_a": a[0],
            "inicio_a": 1995 + 5 * a[1],
            "area_b": b[0],
            "inicio_b": 1995 + 5 * b[1],
            "p_a": c.p_first,
            "p_b": c.p_second,
            "semejanza": c.similarity,
            "veredicto": c.verdict,
        }


def omitir_un_caso(tablas, matrices):
    """Sensibilidad posterior al resultado. Suprime un expediente completo cada vez."""
    for (tema, p), x in tablas.items():
        estados = []
        for j in range(x.shape[1]):
            variante = matrices | {(tema, p): exceso(np.delete(x, j, axis=1))}
            _, r, _ = medir(variante)
            estados.append(r["estado"])
        yield {
            "tema": tema,
            "inicio": 1995 + 5 * p,
            "uso": "prueba" if tema in OBJETIVOS else "ajuste",
            "casos": len(estados),
            "compatibles": estados.count("compatible"),
            "contradicciones": estados.count("contradicción"),
            "indeterminados": estados.count("indeterminado"),
        }


def soporte(matrices, rep):
    for (t, p), d in matrices.items():
        identificadas = np.isfinite(d[np.triu_indices(len(d), 1)])
        yield {
            "rep": rep,
            "tema": t,
            "inicio": 1995 + 5 * p,
            "parejas": len(identificadas),
            "inmoviles": (~identificadas).sum(),
        }


def ejecutar(tablas, replicas, posiciones=1000, repeticiones=3):
    globales, capas, pares = [], [], []
    cobertura, congelado = [], []
    for rep in range(repeticiones + 1):
        if rep == 0:
            matrices = {k: exceso(x) for k, x in tablas.items()}
        else:
            matrices = {
                k: fijo(x, [SEMILLA, rep, i], posiciones) for i, (k, x) in enumerate(tablas.items())
            }
        z, fila, celdas = medir(matrices)
        if rep == 0:
            referencia = z
            influencia = list(omitir_un_caso(tablas, matrices))
            entrenamiento = np.mean(
                [x for (t, _), x in matrices.items() if t not in OBJETIVOS], axis=0
            )
            remuestras = bootstrap(tablas, z, replicas)
        else:
            pares.extend(estudio14(tablas, rep))
            cobertura.extend(soporte(matrices, rep))
            # Sensibilidad posterior. Cambiar solo el control de evaluación.
            prueba = {k: d for k, d in matrices.items() if k[0] in OBJETIVOS}
            _, control, _ = diagnostico(entrenamiento, prueba)
            congelado.append({"rep": rep, **control})
        info = {"control": "caso" if rep == 0 else "juez_caso", "rep": rep}
        globales.append(
            dict(
                **info,
                **fila,
                n=len(z) if z is not None else np.nan,
                menor=min((z > 0).sum(), (z < 0).sum()) if z is not None else np.nan,
                cambios_ajuste=cambios(z, referencia)[0]
                if z is not None and referencia is not None
                else np.nan,
            )
        )
        for (tema, p), datos in celdas.items():
            x = tablas[tema, p]
            mascara = np.isfinite(x).astype(int)
            minimo = (mascara @ mascara.T)[np.triu_indices(len(x), 1)].min()
            capas.append(
                dict(
                    **info,
                    tema=tema,
                    inicio=1995 + 5 * p,
                    casos=x.shape[1],
                    minimo_por_pareja=minimo,
                    **datos,
                )
            )
    return {
        "resumen": globales,
        "capas": capas,
        "remuestras": remuestras,
        "comparacion14": pares,
        "influencia": influencia,
        "soporte": cobertura,
        "congelado": congelado,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path)
    args = parser.parse_args()
    tablas = cargar()
    resultados = ejecutar(tablas, 1000)
    args.directorio.mkdir(parents=True, exist_ok=True)
    for nombre, datos in resultados.items():
        frame = pd.DataFrame(datos)
        frame.to_csv(args.directorio / f"15c-{nombre}.csv", index=False, float_format="%.6f")
        print(frame.to_string(index=False))


if __name__ == "__main__":
    main()

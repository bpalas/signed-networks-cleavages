"""Continuidad descriptiva sobre un panel común. La identidad estricta se evalúa con 15A."""

from itertools import combinations

import numpy as np

from signed_roles.cleavage import estimar, evaluar, evaluar_capa


def cambios(z, w):
    """Índices que cambian tras orientar w hacia z. Un empate impide identificar el núcleo."""
    z, w = np.asarray(z), np.asarray(w)
    if z.ndim != 1 or z.shape != w.shape or not np.isin([z, w], [-1, 1]).all():
        raise ValueError("Se requieren dos particiones binarias del mismo panel.")
    distinto = z != w
    k = int(distinto.sum())
    if k * 2 == len(z):
        return k, None
    return min(k, len(z) - k), set(np.flatnonzero(distinto if k * 2 < len(z) else ~distinto))


def exceso(votos):
    """Actores por casos. Condiciona en quién vota y en el reparto de cada caso."""
    x = np.asarray(votos, dtype=float)
    if x.ndim != 2 or not (np.isnan(x) | (np.abs(x) == 1)).all():
        raise ValueError("Se esperan votos ±1 o ausencias.")
    presentes = np.isfinite(x).astype(float)
    m = presentes.sum(axis=0)
    b = (x == -1).sum(axis=0)
    if np.any((m < 3) | (b == 0) | (b == m)):
        raise ValueError("Se requieren casos divididos con tres votantes como mínimo.")
    y = np.nan_to_num(x)
    total = presentes @ presentes.T
    observado = (total + y @ y.T) / 2
    acuerdo = 1 - 2 * b * (m - b) / (m * (m - 1))
    esperado = (presentes * acuerdo) @ presentes.T
    return np.divide(observado - esperado, total, out=np.full_like(total, np.nan), where=total > 0)


def coseno(a, b):
    """Semejanza cruda y sin diagonal. No aplica la corrección de ruido del estudio 14."""
    i, j = np.triu_indices(len(a), 1)
    x, y = a[i, j], b[i, j]
    d = np.linalg.norm(x) * np.linalg.norm(y)
    return float(x @ y / d) if d > 1e-12 else np.nan


def diagnostico(ajuste, capas):
    """Devuelve el candidato, el resultado global y los detalles de las capas de prueba."""
    z = estimar(ajuste)
    estricto = evaluar(z, capas)
    celdas = {}
    union = set()
    for clave, d in capas.items():
        local = estimar(d) if d is not None else None
        opt = evaluar_capa(local, d)
        k = np.nan
        if z is not None and opt is not None and opt["margen"] > 1e-12:
            k, movidos = cambios(z, local)
            if union is not None:
                union = union | movidos if movidos is not None else None
        else:
            union = None
        fijos = estricto.get("detalle", {}).get(clave, {})
        celdas[clave] = {
            "margen_fijo": fijos.get("margen", np.nan),
            "interno_menor": min(
                fijos.get("dentro_positivo", np.nan), fijos.get("dentro_negativo", np.nan)
            ),
            "oposicion": fijos.get("oposicion", np.nan),
            "ventaja_minima": fijos.get("ventaja_minima", np.nan),
            "margen_local": opt["margen"] if opt else np.nan,
            "cambios": k,
            "pares_cambiados": k * (len(d) - k) if np.isfinite(k) else np.nan,
        }
    radio = np.nan
    if estricto["margen"] is not None:
        radio = np.max([c["cambios"] for c in celdas.values()])
    cosenos = [
        coseno(capas[a], capas[b]) if capas[a] is not None and capas[b] is not None else np.nan
        for a, b in combinations(capas, 2)
        if a[0] == b[0] or a[1] == b[1]
    ]
    return (
        z,
        {
            "estado": estricto["estado"],
            "margen": estricto["margen"],
            "radio": radio,
            "nucleo": len(z) - len(union) if union is not None and np.isfinite(radio) else np.nan,
            "coseno_min": np.min(cosenos) if cosenos and estricto["margen"] is not None else np.nan,
        },
        celdas,
    )

"""Estudio 15A. Clivaje estructural estricto en un panel completo de 4 a 16 actores.

Cada capa es una matriz simétrica de acuerdos en exceso del nulo en una escala común.
La diagonal se ignora. Una pareja sin información se marca con NaN, nunca con cero.
"""

from itertools import product

import numpy as np

_EPS = 1e-12


def _pares(n):
    if not 4 <= n <= 16:
        raise ValueError("La enumeración exacta admite de 4 a 16 actores.")
    return np.triu_indices(n, 1)


def _datos(matriz, n, i, j):
    if matriz is None:
        return None
    a = np.asarray(matriz, dtype=float)
    if a.shape != (n, n):
        raise ValueError("Revisar dimensiones y orden de los actores.")
    x, y = a[i, j], a[j, i]
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        return None
    if not np.allclose(x, y, atol=_EPS, rtol=0):
        raise ValueError("La matriz de acuerdos en exceso debe ser simétrica.")
    return x


def _cortes(n, i, j):
    # Cada fila representa un conjunto de actores que cambia de lado. Excluir al
    # actor 0 evita contar de nuevo el complemento. La primera fila es el vacío.
    bits = np.arange(2 ** (n - 1))[:, None] >> np.arange(n - 1) & 1
    movidos = np.column_stack((np.zeros(len(bits), dtype=bool), bits.astype(bool)))
    return movidos, (movidos[:, i] != movidos[:, j]).astype(float)


def estimar(ajuste):
    """Devuelve el óptimo único salvo signo en datos de ajuste separados, o None.

    Compiten todas las asignaciones, incluida la de un único grupo. Se exige
    al menos una pareja por bando en el óptimo para poder medir cohesión.
    """
    n = len(ajuste)
    i, j = _pares(n)
    x = _datos(ajuste, n, i, j)
    if x is None:
        return None
    movidos, cortes = _cortes(n, i, j)
    # F(v) = suma total de aristas menos dos veces el peso del corte.
    coste = cortes @ x
    opt = np.flatnonzero(coste <= coste.min() + _EPS)
    if len(opt) != 1:
        return None
    lado = movidos[opt[0]]
    if min(lado.sum(), (~lado).sum()) < 2:
        return None
    return np.where(lado, -1, 1)


def _preparar(z):
    """Precalcula los cortes y los signos una sola vez para todas las capas."""
    if z is None:
        return None
    z = np.asarray(z, dtype=float)
    if z.ndim != 1 or not np.isin(z, (-1, 1)).all():
        raise ValueError("Usar exclusivamente -1 y +1 en el panel común.")
    n = len(z)
    i, j = _pares(n)
    if min((z == 1).sum(), (z == -1).sum()) < 2:
        return None
    movidos, cortes = _cortes(n, i, j)
    movidos, cortes = movidos[1:], cortes[1:]
    tamanos = cortes.sum(axis=1)
    signos = z[i] * z[j]

    def medir(matriz):
        x = _datos(matriz, n, i, j)
        if x is None:
            return None
        dentro_p = float(x[(z[i] == 1) & (z[j] == 1)].mean())
        dentro_m = float(x[(z[i] == -1) & (z[j] == -1)].mean())
        ventajas = (cortes @ (x * signos)) / tamanos
        peor = int(ventajas.argmin())
        minimo = float(ventajas[peor])
        # Mover todo un bando ya incluye la oposición entre ambos en el mínimo.
        return {
            "dentro_positivo": dentro_p,
            "dentro_negativo": dentro_m,
            "oposicion": -float(x[signos == -1].mean()),
            "ventaja_minima": minimo,
            "corte_critico": np.flatnonzero(movidos[peor]).tolist(),
            "margen": min(dentro_p, dentro_m, minimo),
        }

    return medir


def evaluar_capa(z, matriz):
    """Devuelve las medidas de una capa, o None sin soporte o sin dos bandos evaluables."""
    medir = _preparar(z)
    return medir(matriz) if medir is not None else None


def _incompleto(motivo):
    return {"estado": "indeterminado", "motivo": motivo, "margen": None}


def evaluar(z, capas, *, tolerancia=0.0):
    """Contrasta una partición fija en una cuadrícula completa {(tema, período): matriz}.

    El orden de los actores y el alcance se fijan antes de evaluar. La tolerancia
    acota el error absoluto por pareja y no representa significación estadística.
    El corte crítico enumera índices desde cero. Un margen negativo contradice
    esta partición concreta, sin descartar la existencia de otra.
    """
    if not np.isfinite(tolerancia) or tolerancia < 0:
        raise ValueError("La tolerancia debe ser finita y no negativa.")
    temas = {k for k, t in capas}
    periodos = {t for k, t in capas}
    if len(temas) < 2 or len(periodos) < 2 or set(capas) != set(product(temas, periodos)):
        return _incompleto("Se requiere una cuadrícula de al menos dos temas y dos períodos.")
    medir = _preparar(z)
    if medir is None:
        return _incompleto("Falta una partición identificada con al menos dos actores por bando.")
    filas = {}
    for clave, matriz in capas.items():
        filas[clave] = medir(matriz)
        if filas[clave] is None:
            return _incompleto(f"Falta soporte para una o más parejas en {clave}.")
    peor_capa = min(filas, key=lambda k: filas[k]["margen"])
    m = filas[peor_capa]["margen"]
    if m > tolerancia + _EPS:
        estado = "compatible"
    elif m < -tolerancia - _EPS:
        estado = "contradicción"
    else:
        estado = "indeterminado"
    return {"estado": estado, "margen": m, "capa_critica": peor_capa, "detalle": filas}

"""Estudio 16. Continuidad de los bandos en el Senado, congresos 99 y 100."""

import argparse
import csv
import io
import re
import zipfile
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.linalg import helmert
from signed_roles import sources
from signed_roles.turnover import cambios, exceso

from scripts.senate_topics import CONTESTED, NO_AREA, early_type, named_bill

BASE = "https://raw.githubusercontent.com/"
VOTOS = (
    BASE + "schochastics/congress/f6aa8844a396cb33f4d8f757789d3fb8ae1a17d1/data/processed/votes/"
)
META = BASE + "pachterlab/CP_2021/043df695f332a28c7257243284a3c4df990b4f09/R/data/voteData.zip"
ARCHIVOS = {
    "senate_099.csv": "1773055f8de062e7ff061ee504b38bfb94474e44b366379c3b97954f858d3256",
    "senate_100.csv": "5dc3e4ba629a24d8d47ba259b39f77cdc0b2825dc36d785ffacd3d1c3276dcd3",
    "R_meta.zip": "d7716b6a59bc6af1c7c6cb9c938cb7721c2d6ea479687efd4640dcadbcf9000f",
}
CONGRESOS = (99, 100)
CLAVE = ["congress", "rollnumber"]
TOTALES = ["yea_count", "nay_count"]
CAPAS = {
    "procedimiento": ("amendment", "passage"),
    "lexico": ("economia", "defensa"),
}
LEXICO = {
    "defensa": r"DEFEN[CS]E|ARMED FORCES|NAVY|ARMY|MILITARY|WEAPON\w*|MISSILE\w*|PENTAGON|NATO|AIR FORCE|VETERAN\w*|PARAMILITARY|WAR\b|ARMAMENT\w*",
    "economia": r"TAX\w*|REVENUE\w*|DEBT|DEFICIT\w*|ECONOM\w*|BUDGET\w*|TREASURY|BANK\w*|FINANC\w*|DOLLAR\w*",
    "exterior": r"FOREIGN|INTERNATIONAL|TRADE|IMPORT\w*|EXPORT\w*|SANCTIONS?|TARIFF\w*|AID|COUNTR\w*",
    "social": r"HEALTH|MEDICA\w*|SOCIAL SECURITY|WELFARE|EDUCATION\w*|SCHOOL\w*|HOSPITAL\w*|HOUSING|LABOR|WORKER\w*|EMPLOY\w*|UNEMPLOY\w*",
    "ambiente": r"LANDS?|POLLUT\w*|ENVIRONMENT\w*|AGRICULTUR\w*|FARM\w*|WATER|FOREST\w*|ENERGY|OIL|GAS|COAL|MINERAL\w*|NUCLEAR POWER",
}
EPS = 1e-10


def descargar(nombre):
    url = META if nombre == "R_meta.zip" else VOTOS + nombre
    ruta = sources.fetch(url, "senate16", nombre, "Voteview, réplicas Schoch y Brandes o CP_2021")
    if sources.sha256(ruta) != ARCHIVOS[nombre]:
        raise ValueError(f"Fuente distinta del protocolo en {nombre}")
    return ruta


def cargar():
    with (
        zipfile.ZipFile(descargar("R_meta.zip")) as archivo,
        archivo.open("Sall_rollcalls.csv") as f,
    ):
        filas = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace"))
        meta = pd.DataFrame(r for r in filas if r["congress"] in {"99", "100"})
    meta = meta[CLAVE + TOTALES + ["date", "dtl_desc"]].astype(dict.fromkeys(CLAVE + TOTALES, int))
    votos = pd.concat(
        pd.read_csv(
            descargar(f"senate_{c:03d}.csv"),
            usecols=CLAVE + TOTALES + ["date", "icpsr", "cast_code"],
        )
        for c in CONGRESOS
    )
    votos = votos[votos.icpsr < 99899].copy()
    votos["voto"] = votos.cast_code.map({1: 1, 6: -1})
    clave = CLAVE + ["date"]
    oficiales = votos[clave + TOTALES].drop_duplicates().set_index(clave)
    pd.testing.assert_frame_equal(
        oficiales.sort_index(), meta.set_index(clave)[TOTALES].sort_index()
    )
    # Los totales publicados incluyen otras categorías. Usar solo votos explícitos.
    conteo = votos.groupby(clave).voto.value_counts().unstack(fill_value=0)
    conteo = conteo[[1, -1]].set_axis(TOTALES, axis=1)
    meta = meta.drop(columns=TOTALES).merge(conteo, on=clave, validate="1:1")
    return votos.merge(proyectos(meta), on=clave, validate="m:1")


def temas(texto):
    grupos = {
        g for g, patron in LEXICO.items() if re.search(r"\b(?:" + patron + ")", texto.upper())
    }
    if not grupos.intersection(CAPAS["lexico"]):
        return "ajuste"
    return grupos.pop() if len(grupos) == 1 else "mixto"


def proyectos(meta):
    if not meta.congress.isin(CONGRESOS).all():
        raise ValueError("Solo se admiten los congresos 99 y 100.")
    d = meta.copy()
    d["proyecto"] = [
        f"{c}-{b[0]}-{b[1]}" if b else None
        for c, b in zip(d.congress, d.dtl_desc.map(named_bill), strict=True)
    ]
    d = d.dropna(subset=["proyecto"])
    d["procedimiento"] = d.dtl_desc.map(lambda x: early_type(x, True))
    total = d[TOTALES].sum(axis=1)
    admite = (total > 0) & (d[TOTALES].min(axis=1) >= CONTESTED * total)
    d = d[admite & ~d.procedimiento.isin(NO_AREA)].sort_values(["date", "rollnumber"])
    d = d.drop_duplicates("proyecto").copy()
    d["lexico"] = d.dtl_desc.map(temas)
    d.loc[~d.procedimiento.isin(CAPAS["procedimiento"]), "procedimiento"] = "ajuste"
    return d[CLAVE + ["date", "proyecto", "procedimiento", "lexico"]]


def particion(d):
    """Inicio espectral y mejoras locales de un actor. No garantiza el óptimo."""
    valores, vectores = np.linalg.eigh(d)
    if valores[-1] - valores[-2] <= EPS or np.min(abs(vectores[:, -1])) <= EPS:
        return None
    z = np.sign(vectores[:, -1])
    while True:
        aportes = z * (d @ z)
        i = np.argmin(aportes)
        if aportes[i] >= -EPS:
            return z if abs(z.sum()) <= len(z) - 4 else None
        z[i] *= -1


def margen(d, z):
    """Cotas inferior y superior del margen. Helmert excluye el vector constante."""
    n = len(z)
    b = d * np.outer(z, z)
    h = helmert(n)
    lap = np.diag(b.sum(axis=1)) - b
    inferior = np.linalg.eigvalsh(h @ lap @ h.T)[0] / n
    i, j = np.triu_indices(n, 1)
    internos = [d[i, j][(z[i] == s) & (z[j] == s)].mean() for s in (-1, 1)]
    oposicion = -d[i, j][z[i] != z[j]].mean()
    superior = min(oposicion, b.sum(axis=1).min() / (n - 1), *internos)
    return float(min(inferior, *internos)), float(superior)


def cola(n, a, b, k):
    """Pr(min(H, n-H) ≤ k) al permutar etiquetas manteniendo ambos tamaños."""
    comun = range(max(0, a + b - n), min(a, b) + 1)
    return sum(
        comb(a, x) * comb(n - a, b - x) for x in comun if min(a + b - 2 * x, n - a - b + 2 * x) <= k
    ) / comb(n, b)


def proyectar(x):
    x = x.to_numpy(float)
    x = x[:, (np.isfinite(x).sum(0) >= 3) & (x == 1).any(0) & (x == -1).any(0)]
    if x.shape[0] < 20 or x.shape[1] < 10:
        return None, x.shape[1]
    d = exceso(x)
    np.fill_diagonal(d, 0)
    return (d if np.isfinite(d).all() else None), x.shape[1]


def comparar(d, z):
    w = particion(d)
    inferior, superior = margen(d, z)
    r = {"cota_fija": inferior, "tope_fijo": superior, "estado": "indeterminado"}
    if w is not None:
        k, _ = cambios(z, w)
        n = len(z)
        r.update(
            cambios=k,
            distancia=k / n,
            pares_cambiados=k * (n - k),
            fraccion_pares=k * (n - k) / comb(n, 2),
            p_perm=cola(n, int((z > 0).sum()), int((w > 0).sum()), k),
            cota_local=margen(d, w)[0],
        )
        if k > 0:
            r["tope_fijo"] = min(superior, (z @ d @ z - w @ d @ w) / (4 * k * (n - k)))
    if inferior > EPS:
        r["estado"] = "certificado"
    elif r["tope_fijo"] < -EPS:
        r["estado"] = "contradicción"
    return r


def analizar(datos, modo):
    tablas = {}
    for (c, nombre), g in datos.groupby(["congress", modo]):
        if nombre in CAPAS[modo] or (nombre == "ajuste" and c == 99):
            tablas[c, nombre] = g.pivot(index="icpsr", columns="proyecto", values="voto")
    claves = [(c, capa) for c in CONGRESOS for capa in CAPAS[modo]]
    if set(tablas) != {(99, "ajuste"), *claves}:
        raise ValueError("Faltan capas del diseño.")
    presentes = [(t.notna().mean(axis=1) >= 0.6) for t in tablas.values()]
    panel = pd.concat(presentes, axis=1).eq(True).all(axis=1)
    actores = panel[panel].index.sort_values()
    matrices = {k: proyectar(t.reindex(actores)) for k, t in tablas.items()}
    ajuste, cantidad = matrices[99, "ajuste"]
    z = particion(ajuste) if ajuste is not None else None
    for c, capa in claves:
        d, cantidad_capa = matrices[c, capa]
        r = {
            "diseno": modo,
            "congreso": c,
            "capa": capa,
            "union": len(panel),
            "panel": len(actores),
            "ajuste": cantidad,
            "proyectos": cantidad_capa,
            "estado": "indeterminado",
        }
        if z is not None and d is not None:
            r.update(comparar(d, z))
        yield r


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directorio", type=Path)
    salida = parser.parse_args().directorio
    datos = cargar()
    tabla = pd.DataFrame(r for modo in CAPAS for r in analizar(datos, modo))
    salida.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(salida / "senate16.csv", index=False, float_format="%.9g")
    print(tabla.to_string(index=False))


if __name__ == "__main__":
    main()

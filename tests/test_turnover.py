from itertools import combinations, product
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from signed_roles.cleavage import evaluar_capa
from signed_roles.turnover import cambios, diagnostico, exceso

from scripts.studies import senate16 as sen
from scripts.studies.court15c import fijo
from scripts.studies.turnover import CONDICIONES, generar

BASE = Path(__file__).resolve().parents[1] / "docs/studies/turnover"


def test_cotas_y_alineacion_sobre_todos_los_grafos_de_cuatro():
    z = np.array([1, 1, -1, -1])
    for signos in product((-1, 1), repeat=6):
        d = np.zeros((4, 4))
        d[np.triu_indices(4, 1)] = signos
        d += d.T
        inf, sup = sen.margen(d, z)
        m = evaluar_capa(z, d)["margen"]
        assert inf - 1e-10 <= m <= sup + 1e-10
    assert cambios(z, -z) == (0, set())
    assert cambios(z, [1, -1, 1, -1]) == (2, None)
    with pytest.raises(ValueError):
        cambios(z, [0, 1, 1, 1])


def test_cola_hipergeometrica_por_enumeracion():
    for k in range(4):
        ds = [len(set(x) ^ set(range(3))) for x in combinations(range(7), 4)]
        assert sen.cola(7, 3, 4, k) == np.mean([min(d, 7 - d) <= k for d in ds])
    with pytest.raises(ValueError):
        sen.proyectos(pd.DataFrame({"congress": [101]}))
    assert sen.temas("MILITARY TAXES") == "mixto"


def test_generador_no_copia_identidades_y_conserva_margenes_de_casos():
    x = np.ones((9, 12))
    x[:3] = -1
    x[8, 2:6] = np.nan
    for cond in CONDICIONES:

        def sim(t, cond=cond):
            return generar({("criminal", 1): t}, *cond, np.random.default_rng(23))[0]["criminal", 1]

        y = sim(x)
        np.testing.assert_equal(y, sim(x[[3, 4, 5, 0, 1, 2, 6, 7, 8]]))
        np.testing.assert_equal(np.isnan(y), np.isnan(x))
        np.testing.assert_equal((x == -1).sum(0), (y == -1).sum(0))


def test_radio_cero_identidad_y_margen_sin_movilidad():
    z = np.array([1, 1, 1, -1, -1])
    d = exceso(np.outer(z, [1, -1, 1, -1]))
    assert d[0, 1] == pytest.approx(0.6)
    assert d[0, 4] == pytest.approx(-0.4)
    capas = dict.fromkeys(product("AB", range(2)), d)
    _, r, _ = diagnostico(d, capas)
    assert r["estado"] == "compatible" and r["radio"] == 0
    w = z.copy()
    w[2] *= -1
    capas["B", 1] = np.outer(w, w)
    _, r, c = diagnostico(d, capas)
    assert r["radio"] == 1 and r["nucleo"] == 4 and c["B", 1]["pares_cambiados"] == 4
    assert np.isnan(fijo(np.tile(z[:, None], (1, 4)), 1, 5)).all()


def test_cuadriculas_y_curvas_publicadas():
    df = pd.read_csv(BASE / "15b.csv")
    assert len(df[df.medida == "compatible"]) == len(CONDICIONES)
    for _, g in df.groupby(["escenario", "fuerza", "cambios"], dropna=False):
        m = g.set_index("medida").exitos
        assert m.compatible + m.indeterminado + m["contradicción"] == 400
        assert (
            m.compatible
            == m.hasta_0
            <= m.hasta_1
            <= m.hasta_2
            <= m.hasta_3
            <= m.hasta_4
            == m.cobertura_radio
        )
    s = pd.read_csv(BASE / "senate16.csv")
    assert len(s) == 8 and set(s.congreso) == {99, 100}
    assert (s.cambios * (s.panel - s.cambios) == s.pares_cambiados).all()
    assert (s.cota_fija <= s.tope_fijo + 1e-8).all()

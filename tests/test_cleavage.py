"""Contrastes exactos del estudio 15A. No requieren votos reales."""

from itertools import product

import numpy as np
import pytest
from signed_roles.cleavage import estimar, evaluar, evaluar_capa

Z = np.array([1, 1, -1, -1])


def ideal(z):
    a = np.outer(z, z).astype(float)
    np.fill_diagonal(a, 0)
    return a


def rejilla(a):
    return dict.fromkeys(product(("X", "Y"), (1, 2)), a)


def test_los_64_grafos_firmados_de_cuatro_actores_frente_a_enumeracion_directa():
    i, j = np.triu_indices(4, 1)
    opciones = np.array([(1, *v) for v in product((-1, 1), repeat=3)])
    for aristas in product((-1, 1), repeat=6):
        a = np.zeros((4, 4))
        a[i, j] = aristas
        a += a.T
        # Enumerar F(v) directamente, sin construir la matriz de cortes.
        valores = np.array([v @ a @ v / 2 for v in opciones])
        optimas = opciones[valores == valores.max()]
        if len(optimas) == 1 and optimas[0].sum() == 0:
            np.testing.assert_array_equal(estimar(a), optimas[0])
        else:
            assert estimar(a) is None

        r = evaluar(Z, rejilla(a))
        unica = len(optimas) == 1 and np.array_equal(optimas[0], Z)
        assert (r["detalle"]["X", 1]["ventaja_minima"] > 0) == unica
        assert (r["estado"] == "compatible") == (unica and a[0, 1] > 0 and a[2, 3] > 0)


def test_el_corte_detecta_el_intercambio_que_ocultan_los_promedios():
    u = np.repeat([1, -1], 8)
    v = u.copy()
    v[7:9] *= -1
    a, b = ideal(u), ideal(v)
    assert (a * b).sum() / (a * a).sum() == pytest.approx(8 / 15)
    capas = {("X", 1): a, ("Y", 1): a, ("X", 2): b, ("Y", 2): b}
    r = evaluar(estimar(a), capas)
    assert r["estado"] == "contradicción"
    assert r["margen"] == pytest.approx(-1)
    d = r["detalle"]["X", 2]
    assert d["dentro_positivo"] == d["dentro_negativo"] == 0.5
    assert d["oposicion"] == 0.5625
    assert d["corte_critico"] == [7, 8]


def test_un_optimo_unico_puede_carecer_de_cohesion_en_un_bando():
    capas = rejilla(ideal(Z))
    b = ideal(Z)
    b[0, 1] = b[1, 0] = -0.1
    capas["Y", 2] = b
    r = evaluar(Z, capas)
    assert r["estado"] == "contradicción"
    assert r["capa_critica"] == ("Y", 2)
    assert r["detalle"]["Y", 2]["ventaja_minima"] > 0
    assert r["margen"] == -0.1
    assert evaluar(-Z, capas)["margen"] == r["margen"]
    assert evaluar_capa(-Z, b)["dentro_negativo"] == -0.1
    assert evaluar(Z, capas, tolerancia=0.1)["estado"] == "indeterminado"


def test_margen_ante_perturbaciones_y_cambio_de_etiquetas():
    a = ideal(Z)
    a[0, 2] = a[2, 0] = 0.1  # Se tolera una arista discordante débil.
    d = evaluar_capa(Z, a)
    assert d["margen"] == pytest.approx((2 - 0.1) / 3)
    assert evaluar_capa(-Z, a) == d
    assert evaluar(Z, rejilla(a), tolerancia=d["margen"])["estado"] == "indeterminado"
    error = 0.6
    assert evaluar(Z, rejilla(a), tolerancia=error)["estado"] == "compatible"
    # Perturbar todas las parejas en el sentido adverso alcanza la cota.
    b = a - error * ideal(Z)
    assert evaluar_capa(Z, b)["margen"] == pytest.approx(d["margen"] - error)
    np.testing.assert_array_equal(estimar(b), Z)


def test_empates_soporte_y_alcance_incompleto():
    a = ideal(Z)
    np.fill_diagonal(a, np.nan)
    np.testing.assert_array_equal(estimar(a), Z)
    assert evaluar(Z, rejilla(a))["estado"] == "compatible"
    assert estimar(np.zeros_like(a)) is None
    assert estimar(np.ones_like(a)) is None
    assert evaluar(None, rejilla(a))["estado"] == "indeterminado"
    assert evaluar([1, -1, -1, -1], rejilla(a))["estado"] == "indeterminado"
    assert evaluar(Z, {("X", 1): a, ("Y", 2): a})["estado"] == "indeterminado"
    assert evaluar(Z, {("X", 1): a, ("X", 2): a})["estado"] == "indeterminado"
    b = a.copy()
    b[0, 2] = b[2, 0] = np.nan
    assert estimar(b) is None
    for matriz in (None, b):
        assert evaluar_capa(Z, matriz) is None
        r = evaluar(Z, rejilla(a) | {("Y", 2): matriz})
        assert r["estado"] == "indeterminado" and r["margen"] is None
    assert evaluar(Z, rejilla(np.zeros_like(a)))["margen"] == 0


def test_entradas_invalidas():
    a = ideal(Z)
    for n in (3, 17):
        with pytest.raises(ValueError):
            estimar(np.eye(n))
    for error in (-1, np.inf, np.nan):
        with pytest.raises(ValueError):
            evaluar(Z, rejilla(a), tolerancia=error)
    with pytest.raises(ValueError):
        evaluar([1, 0, -1, -1], rejilla(a))
    with pytest.raises(ValueError):
        evaluar_capa(Z, np.eye(5))
    a[0, 1] = -1
    with pytest.raises(ValueError):
        estimar(a)

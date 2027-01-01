"""Estudio 16. La posición y el voto al autor provienen de análisis distintos."""

import numpy as np
import pandas as pd
import pytest

from scripts.studies import forum16


def test_cotas_con_redondeo_y_abstenciones():
    # El solapamiento es compatible con un cambio de cuatro o dos de ocho.
    lo, hi, qlo, qhi = forum16.pair_bounds(9, 0.75)
    assert (lo, hi) == (4, 8)
    assert qlo == pytest.approx(12 / 28)
    assert qhi == pytest.approx(3 / 6)
    assert forum16.pair_bounds(4, 0.666667) == pytest.approx((3, 3, 2 / 3, 2 / 3))
    with pytest.raises(ValueError):
        forum16.pair_bounds(3, 0.75)


def panel():
    return pd.DataFrame(
        [(q, p, s) for q in forum16.QUARTERS for p in forum16.PAIRS for s in p.split("+")],
        columns=["quarter", "pair", "topic"],
    ).assign(
        voters=100,
        camp_overlap=0.9,
        halves_within=0.9,
        halves_across=0.8,
        score=0.52,
        null=0.5,
        rate_score=0.51,
        p=0.001,
    )


def test_requiere_ambos_temas_con_correccion_sobre_22():
    data = panel()
    data.loc[1, "rate_score"] = 0.52
    data.loc[3, "p"] = 0.1
    result = forum16.transfer(data)
    assert result.both_pass.sum() == 20
    assert result.holm22.iloc[0] == pytest.approx(0.022)
    assert result.holm22.iloc[1] == pytest.approx(0.1)
    assert result.split_gap.iloc[0] == pytest.approx(0.1)
    with pytest.raises(ValueError):
        forum16.transfer(data.iloc[:-1])
    data.loc[1, "camp_overlap"] = 0.8
    with pytest.raises(ValueError):
        forum16.transfer(data)


def test_aislar_el_efecto_de_retirar_una_seccion():
    sections = pd.DataFrame({"section": sorted(forum16.SECTIONS)}).assign(
        moved=0.07,
        moved_volume=0.04,
        rates_without=0.05,
        rates_chance=0.02,
        rates_future=0.1,
    )
    sections.loc[1, "rates_future"] = 0
    sections.loc[2, "rates_without"] = 0.02
    result = forum16.direct(sections)
    assert result.both_positive.sum() == 14
    np.testing.assert_allclose(result.excess_move, 0.03)
    with pytest.raises(ValueError):
        forum16.direct(sections.iloc[:-1])


def test_reproduce_ambas_tablas_publicadas(tmp_path):
    forum16.run(tmp_path)
    destino = forum16.ROOT / "docs" / "studies" / "turnover"
    for nombre in ("forum.csv", "forum-direct.csv"):
        assert (tmp_path / nombre).read_bytes() == (destino / nombre).read_bytes()
    filas = pd.read_csv(tmp_path / "forum.csv")
    assert filas.groupby("pair").both_pass.sum().to_dict() == {
        "inland+international": 11,
        "sport+web": 10,
    }
    caso = filas.loc[filas.distance.idxmax()]
    assert caso.classified_min == caso.classified_max == 739
    assert caso.distance == pytest.approx(207 / 739, abs=5e-7)
    assert caso.pair_distance_min == pytest.approx(207 * 532 / 272691, abs=5e-7)
    directo = pd.read_csv(tmp_path / "forum-direct.csv")
    assert directo.both_positive.all() and (directo.excess_move > 0).sum() == 9

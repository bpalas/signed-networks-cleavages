"""Comprobar las dos tablas públicas del estudio 15A sin datos externos."""

import csv
from pathlib import Path

import numpy as np

from scripts.studies.cleavage_validation import guardar

ESTUDIO = Path(__file__).resolve().parents[1] / "docs/studies/cleavage"


def test_reproduccion_sintetica_y_cola_exacta(tmp_path):
    guardar(tmp_path)
    for nombre in ["synthetic-results.csv", "single-layer-null.csv"]:
        assert (tmp_path / nombre).read_bytes() == (ESTUDIO / nombre).read_bytes()

    with (tmp_path / "synthetic-results.csv").open(encoding="utf-8") as f:
        escenarios = list(csv.DictReader(f))
    assert [r["estado"] for r in escenarios] == [
        "compatible",
        "contradicción",
        "contradicción",
        "contradicción",
        "indeterminado",
    ]
    np.testing.assert_allclose(
        [float(r["margen"]) for r in escenarios], [1 / 3, -0.5, -0.5, -0.5, 0], atol=1e-6
    )

    with (tmp_path / "single-layer-null.csv").open(encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    conteos = [int(r["tablas"]) for r in filas]
    assert sum(conteos) == 1860
    assert filas[0]["margen"] == escenarios[0]["margen"]
    assert conteos[0] == 20
    assert [int(r["cola_superior"]) for r in filas] == np.cumsum(conteos).tolist()

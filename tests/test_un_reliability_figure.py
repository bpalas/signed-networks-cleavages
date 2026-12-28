"""Synthetic checks on the UN reliability figure."""

from xml.etree import ElementTree

import pytest

from scripts.figures.un_reliability import figure


def sample():
    return [
        {
            "origin": origin,
            "status": "ok",
            "test_pairs": "12",
            "mse_mean": mean,
            "mse_base": "0.0004",
            "mse_concentration": "0.0009",
            "mse_memory": "0.0016",
            "mse_both": "0.0025",
        }
        for origin, mean in zip(("2004", "2009", "2014"), ("0.0001", "0.0004", "0.01"))
    ]


def test_rmse_in_percentage_points_on_one_scale():
    svg = figure(iter(sample()))
    assert figure(reversed(sample())) == svg
    doc = ElementTree.fromstring(svg)
    labels = [item.text for item in doc.findall(".//{*}text")]
    assert labels.index("2005–2009") < labels.index("2010–2014") < labels.index("2015–2019")
    assert labels.count("5,00") == 3
    assert "10,00" in labels and "1,00" in labels
    bars = doc.findall(".//{*}rect[@fill='#086452']")
    assert len(bars) == 15
    assert float(bars[0].get("width")) * 10 == pytest.approx(float(bars[10].get("width")))
    assert bars[1].get("width") == bars[6].get("width") == bars[11].get("width")


def test_unsupported_period_has_no_zero_bars():
    rows = sample()
    rows[1].update(status="no test rows", test_pairs="0", mse_mean="")
    svg = figure(rows)
    assert svg.count(">s/d<") == 5
    assert "Sin evaluación" in svg


def test_reject_missing_origins_and_invalid_scores():
    rows = sample()
    with pytest.raises(ValueError, match="three"):
        figure(rows[:-1])
    with pytest.raises(ValueError, match="Duplicate"):
        figure([*rows, rows[0]])
    for invalid in ["nan", "-0.1", "inf"]:
        rows[0]["mse_memory"] = invalid
        with pytest.raises(ValueError, match="MSE"):
            figure(rows)

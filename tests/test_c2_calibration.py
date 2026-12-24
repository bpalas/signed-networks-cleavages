import numpy as np
import pandas as pd
import pytest

from scripts import c2_calibration as c2


def network(seed=0, n=60, pairs=700):
    """Two windows with one planted axis and strong signal."""
    rng = np.random.default_rng(seed)
    z = np.where(np.arange(n) % 2, 1.0, -1.0)
    u, v = np.triu_indices(n, 1)
    cells = []
    for _ in range(2):
        cells.append({})
        for k in ("train", "pensions", "security"):
            s = rng.choice(len(u), pairs, replace=False)
            cells[-1][k] = u[s], v[s], np.ones(pairs)
    base = [{k: np.zeros(pairs) for k in c} for c in cells]
    signal = [{k: 2.5 for k in c} for c in cells]
    return n, cells, (z, base, signal)


def test_only_a_true_switch_lowers_agreement_when_signal_is_strong():
    n, cells, planted = network()
    rows = [
        c2.statistics(n, c2.draw(cells, *planted, np.random.default_rng(1), share))
        for share in (0, 0.2)
    ]
    assert rows[0]["agreement"] > 0.97
    assert abs(rows[0]["gain_pensions"]) < 0.03
    assert rows[1]["agreement"] == pytest.approx(0.8, abs=0.04)
    assert rows[1]["gain_pensions"] > 0.1


def test_exchange_ignores_orientation():
    z = pd.Series([1, 1, -1, -1])
    held = pd.DataFrame({"i": [0, 0], "j": [1, 2], "sign": [1, -1]})
    parts = dict.fromkeys(c2.chile.TOPICS, held)
    row = c2.exchange((z, parts), (-z, parts))
    assert row["agreement"] == 1 and row["gain_pensions"] == 0


def test_partition_checks():
    data = pd.DataFrame(
        {
            "article_id": ["a", "b", "c"],
            "year": [2014, 2018, 2018],
            "layer": ["train", "train", "pensions"],
            "i": [1, 1, 2],
            "j": [2, 3, 3],
        }
    )
    c2.separate(data)
    with pytest.raises(ValueError, match="crosses"):
        c2.separate(data.assign(article_id="a"))
    with pytest.raises(ValueError, match="order"):
        c2.separate(data.assign(i=9))
    bodies = pd.DataFrame({"body": ["x", "x", "y"]}, index=["a", "b", "c"])
    assert c2.crossing(data, bodies) == {"a", "b"}
    empty = pd.DataFrame({"body": [None, None, "y"]}, index=["a", "b", "c"])
    assert c2.crossing(data, empty) == set()

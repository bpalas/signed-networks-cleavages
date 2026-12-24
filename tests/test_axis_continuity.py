import numpy as np
import pandas as pd

from scripts.axis_continuity import balanced, compare, edges, simulate


def test_orientation_and_common_panel():
    ids = np.arange(4)
    z = pd.Series([1, 1, -1, -1])
    held = {"B": edges(np.outer(z, z), ids)}
    extra = pd.concat([-z, pd.Series([1], index=[9])])
    (row,) = compare((z, held), (extra, held), draws=9)
    assert row["n"] == 4
    assert row["agreement"] == row["local1"] == row["cross1"] == 1
    assert row["gain"] == 0


def test_no_negative_edges():
    z = pd.Series([1, 1, -1, -1])
    window = z, {"B": edges(np.ones((4, 4)), np.arange(4))}
    (row,) = compare(window, window, draws=9)
    assert np.isnan(row["gain"]) and np.isnan(row["p0"])
    assert np.isnan(balanced(np.ones(3), np.ones(3)))


def test_change_is_not_fragmentation():
    for case in ("realignment", "fragmentation"):
        w = simulate(0, case)
        b, c = compare(w[0], w[1], draws=9)
        assert b["local1"] > 0.75
        if case == "realignment":
            assert min(b["gain"], c["gain"]) > 0.25
        else:
            assert abs(b["gain"]) < 0.05
            assert c["local1"] < 0.6

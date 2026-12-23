from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts import axis_continuity as ac
from scripts.b3_stable import replicate, sample


def pilot():
    rows = []
    for year in [2014, 2018, 2022]:
        for i, j in combinations(range(10), 2):
            if (i, j) not in [(0, 1), (0, 2)]:
                rows.append((year, "train", i, j, (-1) ** (i + j)))
        # Reversed pair cancels in aggregation but counts as previously observed.
        rows.extend([(year, "train", 1, 0, 1), (year, "train", 0, 1, -1)])
        for topic in ac.chile.TOPICS:
            rows.extend(
                [
                    (year, topic, 0, 1, -1),
                    (year, topic, 2, 0, 1),
                    (year, topic, 0, 3, -1),
                    (year, topic, 0, 4, 1),
                ]
            )
    frame = pd.DataFrame(rows, columns=["year", "layer", "i", "j", "sign"])
    frame["article_id"] = np.arange(len(frame))
    return frame


def test_previous_pairs_before_aggregation_and_frozen_forecast():
    raw = pilot()
    rows = pd.DataFrame(ac.forward(raw))
    assert len(rows) == 8
    assert set(zip(rows.start, rows.end)) == {(2014, 2018), (2018, 2022)}
    assert (rows[rows.repeated].total == 3).all()
    assert (rows[~rows.repeated].total == 1).all()
    assert (rows[rows.repeated].axis == 1).all()
    assert rows[~rows.repeated].axis.isna().all()
    # Reassign the destination training camps. Earlier predictions must be identical.
    changed = raw.copy()
    mask = (changed.year == 2018) & (changed.layer == "train") & (changed.i == 0)
    changed.loc[mask, "sign"] *= -1
    check = pd.DataFrame(ac.forward(changed))
    pd.testing.assert_frame_equal(rows[rows.start == 2014], check[check.start == 2014])
    assert not check[check.start == 2018].axis.equals(rows[rows.start == 2018].axis)


@pytest.mark.parametrize("column,value", [("layer", "security"), ("year", 2022)])
def test_article_leakage_rejected(column, value):
    raw = pilot()
    raw.loc[1, "article_id"] = raw.loc[0, "article_id"]
    ac.checked_panel(raw)
    raw.loc[1, column] = value
    with pytest.raises(ValueError, match="Article shared"):
        list(ac.forward(raw))


def test_missing_window_rejected():
    raw = pilot()
    with pytest.raises(ValueError, match="three adjacent"):
        ac.checked_panel(raw[raw.year != 2018])


def test_disjoint_layers_and_stable_truth():
    z = np.tile([-1, 1], 80)
    generate, held = sample(np.random.default_rng(42), z)
    fit = generate(0, 1200, 0)
    assert (fit.sign == z[fit.i] * z[fit.j]).all()
    assert not pd.concat([fit, *held.values()]).duplicated(["i", "j"]).any()
    rows = list(replicate(42))
    assert len(rows) == 8
    assert rows == list(replicate(42))


def test_published_coverage_and_gain():
    root = Path(__file__).parents[1] / "docs/research"
    pairs = pd.read_csv(root / "axis-pairs.csv")
    assert len(pairs) == 8
    assert not pairs.duplicated(["start", "end", "layer", "repeated"]).any()
    assert (pairs.positive + pairs.negative <= pairs.total).all()
    assert (pairs.end == pairs.start + 4).all()
    assert (pairs[~pairs.repeated].axis > pairs[~pairs.repeated].frequency).all()
    panel = pd.read_csv(root / "axis-empirical.csv").query("network == 'Chile'")
    assert len(panel) == 4
    expected = (panel.local0 + panel.local1 - panel.cross0 - panel.cross1) / 2
    np.testing.assert_allclose(panel.gain, expected, atol=2e-6)


def test_reversing_windows_preserves_symmetric_gain():
    for row in replicate(271828):
        assert row["gain_pp"] == pytest.approx((row["forward_pp"] + row["reverse_pp"]) / 2)

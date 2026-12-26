import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_memory as dm


@pytest.fixture
def published():
    files = [dm.DOCS / f"derstandard-persistence{s}.csv" for s in ("", "-extra")]
    return pd.concat(map(pd.read_csv, files), ignore_index=True)


def test_global_holm_and_effect_thresholds(published):
    rows = dm.new_pairs(published)
    assert rows.groupby("topic").strong.sum().to_dict() == {
        "inland": 12,
        "international": 12,
        "sport": 8,
        "web": 12,
    }
    assert rows.holm48.min() == pytest.approx(48 * rows.new_p.min())
    published.loc[0, "new_score"] = published.loc[0, "new_null"] + 0.019
    published.loc[1, "new_rate_score"] = published.loc[1, "new_score"]
    assert not dm.new_pairs(published).strong.iloc[:2].any()


def test_incomplete_or_substituted_family_is_rejected(published):
    with pytest.raises(ValueError):
        dm.new_pairs(published.iloc[:-1])
    published.loc[0, "quarter"] = "2022q2"
    with pytest.raises(ValueError):
        dm.new_pairs(published)


def test_matched_redraw_rates_and_panel():
    rates = dm.scenarios()
    for h in rates.values():
        assert h.mean() == pytest.approx(rates["constant"].mean())
    assert np.diff(rates["cubic"]).min() > 0
    assert np.argmax(rates["pulse"]) + 1 == dm.LAST
    camps = dm.panel(np.random.default_rng(1), rates["pulse"], n=100)
    assert camps.shape == (100, 13, 2)
    assert np.array_equal(camps[:, :, 0] == 0, camps[:, :, 1] == 0)


def test_smooth_acceleration_can_trigger_last_date(monkeypatch):
    monkeypatch.setattr(dm, "BOOTSTRAPS", 100)
    table = dm.summarize(dm.simulate((key, h, 0)) for key, h in dm.scenarios().items())
    assert table.set_index("scenario").n_at_last.to_dict() == {
        "constant": 0,
        "cubic": 1,
        "pulse": 1,
    }

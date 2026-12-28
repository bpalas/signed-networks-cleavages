"""G4 temporal splits and common support, with synthetic data only."""

import numpy as np
import pandas as pd
import pytest

from scripts.studies.un_reliability import reliability


def sample():
    return pd.DataFrame(
        {
            "origin": [1999, 2004, 2004, 2009, 2014],
            "first": ["a"] * 5,
            "second": ["b", "b", "c", "b", "b"],
            "disagreement": 0.2,
            "activity": 100,
            "coverage": 0.8,
            "small_share": 0.3,
            "concentration": 0.5,
            "memory": [0.0, 1.0, 1.0, 1.0, 0.0],
            "min_gain": [0.0, 1.0, 1.0, 0.0, 0.0],
        }
    )


def test_equal_origin_weights_and_unpenalized_intercept():
    scores = reliability(sample()).set_index("origin")
    assert scores.loc[2004, "mse_both"] == pytest.approx(1)
    row = scores.loc[2009]
    assert (row.train_origins, row.train_pairs, row.test_pairs) == (2, 3, 1)
    # Both origins weigh 1/2. Only memory varies, standardized to -1 and +1.
    assert row.mse_mean == row.mse_base == row.mse_concentration == pytest.approx(0.5**2)
    assert row.mse_memory == row.mse_both == pytest.approx((0.5 + 0.5 / 1.1) ** 2)


def test_future_values_and_target_rows_do_not_enter_fit_or_scaling():
    data = sample()
    original = reliability(data)
    data.loc[data.origin == 2014, ["memory", "min_gain", "activity"]] = [0.8, -1, 500]
    pd.testing.assert_frame_equal(original.iloc[:2], reliability(data).iloc[:2])
    # A changed target leaves its forecast at the training-only value.
    data.loc[data.origin == 2009, "min_gain"] = 0.7
    assert reliability(data).iloc[1].mse_both == pytest.approx((0.7 - 0.5 - 0.5 / 1.1) ** 2)


def test_all_models_share_support_and_missing_cuts_remain_visible():
    data = sample()
    data.loc[0, "min_gain"] = np.nan
    data.loc[2, "memory"] = np.inf
    data.loc[3, "concentration"] = np.nan
    result = reliability(data)
    assert list(result.status) == ["no training rows", "no test rows", "ok"]
    assert list(result.test_pairs) == [1, 0, 1]
    assert list(result.train_pairs) == [0, 1, 1]
    assert result.filter(like="mse_").iloc[:2].isna().all().all()
    assert (result.filter(like="mse_").iloc[2] == 1).all()


def test_reject_overlapping_horizon_and_duplicate_pairs():
    data = sample()
    with pytest.raises(ValueError, match="five-year"):
        reliability(data.assign(test_end=data.origin + 6))
    data.loc[2, ["first", "second"]] = ["b", "a"]
    with pytest.raises(ValueError, match="Duplicate"):
        reliability(data)

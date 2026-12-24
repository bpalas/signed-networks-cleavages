import numpy as np
import pandas as pd
import pytest

from scripts.df4_profile import partial_conjunction, profile, summarize


def test_strict_majority():
    assert partial_conjunction([0.01, 0.02, 0.9]) == pytest.approx(0.04)
    assert partial_conjunction([0.01, 0.02, 0.9, 0.99]) == 1
    assert partial_conjunction([0.02, 0.3]) == 0.3
    with pytest.raises(ValueError):
        partial_conjunction([0.1, np.nan])


def test_joint_requires_both_indicators_and_variants():
    frame = pd.DataFrame(
        [
            {"clause": "cl3", "network_id": name, "statistic": stat, "unit": 0, "p": 0.001}
            for name in ["alpha", "alpha-negative"]
            for stat in ["r", "agreement"]
        ]
    )
    frame["excess"] = [0.4, 0.3, 0.1, 0.2]
    assert summarize(frame, "alpha").delta_r.item() == 0.1
    frame.loc[3, "p"] = 0.8
    assert summarize(frame, "alpha").p_majority.item() == 0.8
    with pytest.raises(ValueError):
        summarize(frame.iloc[:-1], "alpha")


def test_perfect_null_agreement():
    frame = pd.DataFrame(
        [
            {
                "clause": "cl3",
                "network_id": "un",
                "statistic": "agreement",
                "unit": 1,
                "obs": 1.0,
                "null_mean": 1.0,
                "null_sd": 0.0,
                "p": 1.0,
            }
        ]
    )
    row = profile(frame).iloc[0]
    assert row.excess == 0 and np.isnan(row.z) and not row.significant

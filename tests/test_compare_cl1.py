from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest
from signed_roles.cl1 import run_cl1

from scripts.compare_cl1 import compare


def test_wrapper_is_explicit_and_forwards_settings(tmp_path):
    with patch("signed_roles.cl1.subprocess.run") as run:
        run_cl1(
            [Path("a.arrow"), Path("b.arrow")],
            tmp_path,
            threads=2,
            reps=199,
            seq_h=10,
            null_seed=12,
            pcd_seed=43,
            binary=Path("bin"),
        )
        run.assert_called_once_with(
            [
                str(Path("bin").resolve()),
                "cl1",
                "--input",
                str(Path("a.arrow").resolve()),
                "--input",
                str(Path("b.arrow").resolve()),
                "--out-dir",
                str(tmp_path),
                "--reps",
                "199",
                "--seq-h",
                "10",
                "--threads",
                "2",
                "--null-seed",
                "12",
                "--pcd-seed",
                "43",
            ],
            check=True,
        )
    with pytest.raises(ValueError):
        run_cl1([], tmp_path)


@pytest.fixture
def example():
    rows = pd.DataFrame(
        {
            "statistic": ["pol_e", "cc_pos", "cc_neg", "assigned_share", "concordance"],
            "clause": ["cl1"] * 4 + ["cl4"],
            "network_id": "sample",
            "unit": 0,
            "n": 12,
            "p": 0.04,
            "obs": 0.5,
            "null_mean": 0.2,
            "reps": 199,
        }
    )
    return rows, rows.loc[:0, ["network_id", "unit", "n"]]


def test_decision_change_only_on_primary_metrics(example):
    rows, panels = example
    hybrid = rows.copy()
    hybrid.loc[1:, "p"] = 0.06
    result = compare(rows, hybrid, panels)
    assert result.decision_change.dropna().tolist() == [False, True]


def test_reject_incomplete_or_duplicate_comparisons(example):
    rows, panels = example
    for bad in (rows.iloc[1:], pd.concat([rows, rows]), rows.assign(n=13)):
        with pytest.raises(ValueError):
            compare(rows, bad, panels)

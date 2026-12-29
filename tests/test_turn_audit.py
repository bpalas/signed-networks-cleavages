"""Check the paired audit with synthetic panels only."""

from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.studies import turn_audit as study


def source():
    return SimpleNamespace(
        windows=((1, 1, 2, 3), (4, 4, 5, 6)),
        plan=[
            (2, ("a", "b"), np.arange(4), [], []),
            (5, ("a", "b"), np.arange(1, 5), [], []),
        ],
    )


def camps():
    return np.array(
        [
            [1, 1, -1, -1, 1],
            [1, 1, -1, -1, 1],
            [1, -1, 1, -1, 1],
            [1, 1, -1, -1, 1],
            [1, 1, -1, -1, 1],
            [1, -1, 1, 1, -1],
        ]
    )


def test_overlap_is_panel_specific_and_invariant_to_camp_sign():
    planted = camps()
    assert study.planted_overlap(source(), planted) == {2: 0.0, 5: 1.0}
    planted[5] *= -1
    assert study.planted_overlap(source(), planted) == {2: 0.0, 5: 1.0}
    planted[2] = 1
    with pytest.raises(ValueError, match="constant"):
        study.planted_overlap(source(), planted)
    sample = source()
    sample.plan.append((2, ("a", "c"), np.arange(3), [], []))
    with pytest.raises(ValueError, match="fixed panel"):
        study.planted_overlap(sample, camps())


def test_assessments_share_ballots_and_stratify_family_by_largest_overlap(monkeypatch):
    ballots = object()
    calls = []

    def simulate(source, scenario, strength, rng, *, legacy, return_camps):
        assert scenario == "turn" and legacy and return_camps
        return ballots, None, camps()

    def assess(source, votes, seed, *, screen, legacy):
        assert votes is ballots
        calls.append((seed, screen, legacy))
        return pd.DataFrame({"origin": [2, 2, 5, 5], "passes": [False, False, True, legacy]})

    monkeypatch.setattr(study.cal, "simulate_votes", simulate)
    monkeypatch.setattr(study.cal, "assess", assess)
    result = study.summarize(study.audit(source(), seeds=[25]))
    assert calls == [(26, 60, True), (26, None, False)]
    data = result.set_index(["method", "unit", "band"])
    assert data.loc["reversed_full", "origin", "all"].to_dict() == {
        "n": 2,
        "declared": 1,
        "pairs": 4,
        "passed_pairs": 1,
    }
    assert data.loc["legacy", "family", "gt_025"].passed_pairs == 2
    assert data.loc["legacy", "family", "le_005"].n == 0
    assert data.loc["legacy", "origin", "le_005"].n == 1


def test_strata_are_disjoint_and_cover_all_pairs_at_boundaries():
    values = [0.05, 0.25, 0.251]
    rows = [("legacy", "origin", v, 15, i) for i, v in enumerate(values)]
    result = study.summarize(rows).set_index("band")
    assert list(result.n) == [3, 1, 1, 1]
    assert list(result.passed_pairs) == [3, 0, 1, 2]

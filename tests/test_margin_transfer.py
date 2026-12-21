import numpy as np
import pytest

from scripts.margin_transfer import assess, path, trade
from scripts.minority_control import simulate
from scripts.un_transfer import sensitivities


def test_trade_preserves_mask_and_both_margins():
    x = np.array([[1, -1, 1], [-1, 1, np.nan], [np.nan, 1, -1], [1, 1, -1]], float)
    original = x.copy()
    rng = np.random.default_rng(19)
    moved = False
    for _ in range(100):
        trade(x, *rng.choice(3, 2, replace=False), rng)
        moved |= not np.array_equal(x, original, equal_nan=True)
        np.testing.assert_array_equal(np.isnan(x), np.isnan(original))
        for dim in [0, 1]:
            np.testing.assert_array_equal(np.nansum(x, dim), np.nansum(original, dim))
    assert moved


def test_observation_is_on_path_and_input_not_mutated():
    x = np.array([[1, -1], [-1, 1], [1, -1], [-1, 1]], float)
    pred = x[:, 0].copy()[None, :]
    frozen = x.copy()
    scores, j = path(pred, x, 72, 100)
    assert scores[j, 0] == 1 and scores.min() < 1
    np.testing.assert_array_equal(x, frozen)
    a, b, _ = sensitivities(pred, x)
    assert scores[j, 0] == pytest.approx(((a + b) / 2).mean())


def test_frozen_ballots_do_not_reject():
    votes = np.array([[1, 1], [1, 1], [-1, -1]], float)
    pred = [votes[:, 0]]
    row = next(assess("test", 0, "topic", pred, votes, 5))
    assert row["score"] == row["reference"] == row["p"] == 1
    assert row["broad"] == 2
    assert next(assess("test", 0, "topic", pred, abs(votes), 5))["evaluated"] == 0


def test_switching_proposal_orientation_preserves_pair_information():
    fixed = simulate(20, 70, False)
    alternate = simulate(20, 70, True)
    np.testing.assert_allclose(np.delete(fixed, 1), np.delete(alternate, 1))

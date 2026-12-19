import numpy as np
import pandas as pd
import pytest

from scripts.continuity_audit import curve, matrix, similarity, simulate
from scripts.industry_persistence import transfer


def test_orientation_and_degenerate_camps():
    x = np.array([1, 2, -3])
    assert similarity(x, -x) == pytest.approx(1)
    assert np.isnan(similarity(np.ones(3), x))


def test_title_repeats_count_once():
    x = pd.DataFrame({"a": [1, 1, -1], "b": [1, 1, -1], "c": [1, -1, 1]})
    meta = pd.DataFrame({"family": ["same", "same", "other"]}, index=x.columns)
    np.testing.assert_allclose(matrix(x, meta, True), matrix(x[["a", "c"]], meta, False))


def test_confirmation_uses_disjoint_observations():
    a = np.array([1, 1, -1, -1])
    b = np.array([1, -1, 1, -1])
    assert curve([a, a, b, a, a, a])[5:8] == pytest.approx([1, 1, 1])
    assert curve([a, a, a, b, b, b])[5:8] == pytest.approx([1, 0, 1])


def test_weak_measurement_has_same_latent_transition():
    latent, _ = simulate(42, "break")
    noisy, _ = simulate(42, "weak_break")
    np.testing.assert_allclose(latent[0], noisy[0])
    assert noisy[0, 2] == 0


def test_signed_transfer_requires_both_classes():
    z = np.array([1.0, 1.0, -1.0])
    assert transfer(z, np.outer(z, z)) == 1
    assert np.isnan(transfer(z, np.ones((3, 3))))


def test_weighted_null_scores_each_row_with_its_own_weights():
    from scripts.margin_transfer import path

    votes = np.array([[1.0, 1.0], [-1.0, 1.0], [1.0, -1.0], [-1.0, -1.0]])
    pred = np.stack([votes[:, 0], votes[:, 0]])
    scores, idx = path(pred, votes, 10, size=8, weights=np.eye(2))
    assert scores[idx, 0] == 1
    assert scores[idx, 1] == pytest.approx(0.25)

import numpy as np
import pytest

from scripts.vote_replication import axes, experiment, project


def test_projection_is_invariant_to_vote_orientation():
    votes = np.array([[1, -1], [-1, -1], [np.nan, 1]])
    residuals = project(votes)
    np.testing.assert_allclose(residuals[0], [1, -1, 0])
    np.testing.assert_allclose(residuals.sum(axis=1), 0, atol=1e-14)
    flipped = project(votes * [-1, 1])
    np.testing.assert_allclose(residuals.T @ residuals, flipped.T @ flipped)


def test_isolated_actor_rejected():
    with pytest.raises(ValueError, match="Isolated"):
        axes(np.eye(3))


def test_identical_layers_have_one_axis_and_no_change():
    vote = np.tile([[1], [-1], [1], [-1]], (1, 5))
    rows = list(experiment("example", list("abc"), [[vote, vote]] * 3, 9, 12))
    assert len(rows) == 2
    for row in rows:
        assert row["before"] == pytest.approx(1)
        assert row["delta"] == pytest.approx(0)
        assert row["p_change"] == 1

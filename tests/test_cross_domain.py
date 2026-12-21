from itertools import combinations, permutations

import numpy as np
import pandas as pd
import pytest

from scripts.domain_comparison import ideal_accuracy
from scripts.genre_transfer import forecast, tables
from scripts.robustness import alignment
from scripts.un_transfer import sensitivities


@pytest.mark.parametrize("n", [4, 6, 8, 10])
def test_exact_pair_transfer(n):
    z = np.repeat([-1.0, 1.0], n // 2)
    for positive in combinations(range(n), n // 2):
        target = -np.ones(n)
        target[list(positive)] = 1
        a, b, _ = sensitivities(z[None, :], target[:, None])
        assert ideal_accuracy(n, alignment([target, z])) == pytest.approx((a + b).item() / 2)


def test_mean_alignment_over_random_source_and_exclusion():
    rng = np.random.default_rng(18)
    labels = np.stack([rng.permutation(np.repeat([-1.0, 1.0], 8)) for _ in range(6)])
    empirical = []
    for train, test in permutations(labels, 2):
        a, b, _ = sensitivities(train[None, :], test[:, None])
        empirical.append((a + b).item() / 2)
    assert ideal_accuracy(16, alignment(labels)) == pytest.approx(np.mean(empirical))


def test_identical_inputs_allow_an_orthogonal_target():
    z = np.array([1, 1, -1, -1])
    pred, a = forecast([z] * 5)
    assert a == pytest.approx(1)
    same, diff, _ = sensitivities(pred[None, :], np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]]))
    np.testing.assert_allclose((same + diff) / 2, [[1, 0.25]])


def test_neutral_ratings_count_only_for_activity():
    x = pd.DataFrame(
        {
            "actor": [1, 1, 2, 2, 3],
            "event": [8, 9, 8, 9, 9],
            "topic": ["a", "b", "a", "b", "b"],
            "rating": [2, 4, 5, 3, 1],
        }
    )
    data = tables(x, ["a", "b"], 1)
    np.testing.assert_equal(data["a"].ravel(), [-1, 1])
    np.testing.assert_equal(data["b"].ravel(), [1, np.nan])
    x.loc[0, "event"] = 9
    with pytest.raises(ValueError, match="several topics"):
        tables(x, ["a", "b"], 1)

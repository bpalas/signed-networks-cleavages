from itertools import combinations

import numpy as np
import pandas as pd
import pytest

from scripts.pcd_stability import exact_p, orient, pol_e, stability


def test_two_group_tail_matches_exhaustive_permutations():
    group = np.arange(13) < 6
    sides = np.array(
        [
            [1] * 6 + [-1] * 7,
            [1, -1] * 6 + [0],
            [1] * 13,
            [0, 1, 1, 1, -1, 1, -1, -1, 1, 0, 0, -1, 1],
        ]
    )
    for side, p in zip(sides, exact_p(sides, group), strict=True):
        active = side != 0
        positive = side[active] > 0
        n = active.sum()

        def score(a, positive=positive, n=n):
            hits = (positive == a).sum()
            return max(hits, n - hits)

        actual = score(group[active])
        scores = [
            score(np.isin(np.arange(n), idx)) for idx in combinations(range(n), group[active].sum())
        ]
        assert p == pytest.approx(np.mean(np.array(scores) >= actual))
    np.testing.assert_allclose(exact_p(sides, group), exact_p(-sides, group))


def test_insufficient_coverage():
    with pytest.raises(ValueError):
        exact_p(np.ones((1, 9)), np.arange(9) < 4)


def test_orientation_preserves_neutrals_and_ties():
    x = np.array([[1, -1, 0], [-1, 1, 0], [1, 1, 0]])
    np.testing.assert_array_equal(orient(x[0], x), [x[0], x[0], x[2]])
    np.testing.assert_allclose(stability(x), [1, 2 / 3, 1])


def test_pol_e_ignores_neutral_edges_and_global_orientation():
    edges = pd.DataFrame({"u": [1, 1, 3], "v": [3, 5, 5], "sign": [1, -1, 1]})
    x = np.array([[1, 1, -1], [-1, -1, 1], [1, 0, -1]])
    np.testing.assert_allclose(pol_e(x, edges, pd.Index([1, 3, 5])), [1 / 3, 1 / 3, 1])

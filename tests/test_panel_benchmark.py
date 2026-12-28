from itertools import combinations

import numpy as np
import pytest

from scripts.panel_communities import communities, evaluate, graph_for, pcd
from scripts.panel_sources import un_title
from scripts.panel_topics import pair_metrics


def test_neutral_is_not_absence():
    x = np.tile([1, 1, -1, 0, np.nan], (6, 1))
    a = graph_for(x, False)
    b = graph_for(x, True)
    assert not a[3].any() and b[3].any()
    assert not b[4].any()
    assert np.allclose(a, a.T) and not a.diagonal().any()


def test_pair_sums_equal_direct_enumeration():
    v = np.array([1, 1, 1, -1, -1, 0, np.nan])
    z = np.array([-1.0, 1, 0, 1, 1, -1, 1])
    truth, pred = zip(
        *[(v[i] * v[j], z[i] * z[j]) for i, j in combinations(range(5), 2)], strict=True
    )
    t, p = np.array(truth), np.array(pred)

    def direct(t, p):
        return np.mean([((1 + p[t == s] * s) / 2).mean() for s in [-1, 1]])

    covered = p != 0
    assert np.allclose(
        evaluate(v[None, :], z)[0], [direct(t, p), direct(t[covered], p[covered]), covered.mean()]
    )
    assert np.isnan(evaluate(np.ones((1, len(z))), z)).all()
    assert evaluate(v[None, :], np.zeros(len(v)))[0, 0] == 0.5


def test_local_optimum_with_neutral():
    z = np.array([1, 1, -1, -1, 0], float)
    a = np.outer(z, z)
    np.fill_diagonal(a, 0)
    a[4, 0] = a[0, 4] = 0.01

    def objective(x):
        return x @ a @ x / 2 - 0.35 / len(x) * sum((x == s).sum() ** 2 for s in (-1, 1))

    result = pcd(a, np.ones(len(z)), 0.35)
    assert result[-1] == 0
    for i in range(len(z)):
        for label in [-1, 0, 1]:
            candidate = result.copy()
            candidate[i] = label
            assert objective(candidate) <= objective(result) + 1e-10
    assert not any(x.any() for x in communities(np.zeros((4, 4))).values())


def test_pair_metrics_and_un_metadata():
    assert un_title("A/73/251 54 - A new treaty. - DISARMAMENT") == "A new treaty."
    pytest.importorskip("sklearn")
    s = pair_metrics([1, 1, 2, 2], [1, 1, 1, 2])
    assert s["precision"] == pytest.approx(1 / 3) and s["recall"] == 0.5
    assert s["f1"] == 0.4

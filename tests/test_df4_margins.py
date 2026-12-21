import numpy as np
import pandas as pd
import pytest

from scripts.df4_margins import project, step, summarize, trace


def test_frozen_mask_and_margins():
    rng = np.random.default_rng(312)
    x = rng.choice([1.0, -1.0, np.nan], (11, 29))
    old = x.copy()
    step(x, rng, 10)
    assert np.any(np.nan_to_num(x) != np.nan_to_num(old))
    np.testing.assert_array_equal(np.isnan(x), np.isnan(old))
    for axis in (0, 1):
        np.testing.assert_array_equal(np.nansum(x, axis), np.nansum(old, axis))


def test_trace_preserves_original_and_sign_orientation():
    x = np.array(
        [[1.0, -1.0, np.nan], [-1.0, 1.0, np.nan], [1.0, -1.0, np.nan], [-1.0, 1.0, np.nan]]
    )
    old = x.copy()
    z = np.tile(x[:, 0], (2, 1))
    scores, counts, index = trace(z, [x], 12, 20, 2)
    assert (scores[index] == 1).all() and (counts[index] == 6).all()
    assert scores.min() < 1
    np.testing.assert_array_equal(scores, trace(-z, [x], 12, 20, 2)[0])
    np.testing.assert_array_equal(x, old)
    np.testing.assert_allclose(project(x)[0], np.nan_to_num(x) @ np.nan_to_num(x).T)


def test_one_projection_can_block_conjunction():
    rows = pd.DataFrame(
        [
            {
                "dataset": "a",
                "topic": k,
                "variant": v,
                "sweeps": s,
                "p": 0.001,
                "excess": 0.1,
                "edge_excess": 0.2,
            }
            for k in ["a", "b"]
            for v in ["raw", "centered"]
            for s in [2, 4]
        ]
    )
    rows.loc[0, "p"] = 0.6
    assert summarize(rows).holm.item() == 0.6
    with pytest.raises(ValueError):
        summarize(rows.iloc[1:])


def test_undirected_signed_degree_constraints():
    from scripts.df4_degrees import sweep, walk

    rng = np.random.default_rng(91)
    x = np.triu(rng.choice([-1, 0, 1], size=(31, 31)), 1)
    a = x + x.T
    original = a.copy()
    for _ in range(40):
        sweep(a, rng)
    assert np.any(a != original)
    np.testing.assert_array_equal(a, a.T)
    np.testing.assert_array_equal(abs(original), abs(a))
    for sign in (-1, 1):
        np.testing.assert_array_equal((a == sign).sum(0), (original == sign).sum(0))
    z = np.array([1, 1, -1, -1])
    frozen = np.ones((4, 4), int) - np.eye(4, dtype=int)
    result = walk(frozen, z, 10, 2, 12)
    assert result["p"] == 1 and result["distinct"] == 1 and result["mean_changed"] == 0

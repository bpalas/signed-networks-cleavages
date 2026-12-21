import numpy as np
import pandas as pd
import pytest

from scripts.directional_transfer import evaluate, forecasts, statistics, summarize, trace


def test_matched_forecasts_are_orientation_invariant():
    z = np.array([1, 1, -1, -1, 0])
    b = np.array([1, -1, 1, -1, 1])
    g = np.outer(z, z)
    g[0, 1] = g[1, 0] = 0
    pred = forecasts(z, b)
    scores, n = evaluate(g, pred)
    assert n == 5 and scores[0] == 1 and scores[1] == pytest.approx(2 / 5)
    np.testing.assert_array_equal(evaluate(g, forecasts(-z, b))[0], scores)
    with pytest.raises(ValueError):
        evaluate(g, forecasts(np.zeros_like(z), b))


def test_no_increment_when_forecasts_identical():
    z = np.array([1, -1, 1, -1])
    g = np.outer(z, z)
    np.fill_diagonal(g, 0)
    original = g.copy()
    scores, counts, idx = trace(g, [forecasts(z, -z)], 1, 40, 2, False)
    row = statistics(scores[:, 0], idx)
    assert row["gain"] == 0 and row["gain_p"] == 1 and (counts == 6).all()
    np.testing.assert_array_equal(g, original)


def test_joint_variants_and_correction():
    data = pd.DataFrame(
        [
            {
                "dataset": "x",
                "start": 1,
                "end": 2,
                "source": a,
                "target": 1 - a,
                "variant": v,
                "cross_p": 0.01,
                "gain_p": 0.01,
                "cross_excess": 0.1,
                "gain": 0.03,
            }
            for a in (0, 1)
            for v in ("a", "b")
        ]
    )
    data.loc[0, "gain_p"] = 0.9
    result = summarize(data)
    np.testing.assert_allclose(result.gain_holm, [0.9, 0.02])
    with pytest.raises(ValueError):
        summarize(data.iloc[1:])

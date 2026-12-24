import numpy as np
import pandas as pd

from scripts.c2_matched import balanced, summarize


def test_balance_and_actor_weights():
    y = np.array([1, 1, -1])
    x = np.array([1, 0, 1])
    assert np.allclose(balanced(y, x, np.array([[1, 1, 1], [0, 1, 1]])), [0.75, 0.5])


def test_common_only():
    t = pd.DataFrame(
        {
            "i": [1, 3, 5, 7, 9],
            "j": [2, 4, 6, 8, 10],
            "sign": [1, 1, -1, -1, 1],
            "old": [1, 1, 1, -1, np.nan],
            "recent": [1, 1, -1, -1, -1],
        }
    )
    frame = pd.concat([t.assign(layer="pensions"), t.assign(layer="security")])
    out = summarize(frame)
    assert out.common[0] == 4 and out.corrected[0] == 1 and out.lost[0] == 0
    assert out.delta.tolist() == [0.25, 0.25, 0]
    assert out.low[2] == out.high[2] == 0

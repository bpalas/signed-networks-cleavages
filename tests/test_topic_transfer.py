import numpy as np
import pandas as pd

from scripts.topic_transfer import draws, spectrum, transfer


def test_transfer():
    b = pd.DataFrame({"i": 0, "j": range(1, 22), "sign": [1] * 11 + [-1] * 10})
    p = pd.DataFrame({"z": [1, -1] + [1] * 10 + [-1] * 10, "strata": [0] * 22})
    z = draws(p, np.random.default_rng(1))
    assert (z.sum(axis=1) == p.z.sum()).all()
    a = b.iloc[:1].assign(sign=0)
    row, v = transfer(a, b, p, z)
    assert row["unseen"] == 20 and v[0] == 1
    assert transfer(a, b.iloc[:-1], p, z)[1] is None


def test_dimensions():
    assert np.allclose(spectrum(np.eye(3)), [1 / 3, 3])
    assert np.allclose(spectrum(np.array([[1, -1], [0, 0]])), [1, 1])

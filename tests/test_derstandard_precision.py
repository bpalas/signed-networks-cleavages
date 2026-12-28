import numpy as np
import pytest

from scripts.derstandard_precision import measures


def test_measures_match_brute_force_with_weights():
    rng = np.random.default_rng(0)
    n = 25
    sign = np.triu(rng.integers(-1, 2, (n, n)), 1)
    sign += sign.T
    z, w = rng.integers(-1, 2, n), rng.exponential(size=n)
    for weight in (np.ones(n), w):
        c = {(p, y): 0.0 for p in (1, -1) for y in (1, -1)}
        for i in range(n):
            for j in range(i):
                if sign[i, j] and z[i] * z[j]:
                    c[z[i] * z[j], sign[i, j]] += weight[i] * weight[j]
        m = measures((sign > 0) * 1.0, (sign < 0) * 1.0, z, weight[None])
        assert m["agree_precision"][0] == pytest.approx(c[1, 1] / (c[1, 1] + c[1, -1]))
        assert m["conflict_precision"][0] == pytest.approx(c[-1, -1] / (c[-1, -1] + c[-1, 1]))
        assert m["agree_recall"][0] == pytest.approx(c[1, 1] / (c[1, 1] + c[-1, 1]))
        assert m["conflict_share"][0] == pytest.approx((c[1, -1] + c[-1, -1]) / sum(c.values()))

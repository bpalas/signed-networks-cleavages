from itertools import product

import numpy as np
import pytest

from scripts.emergence import edges, expectation, fit, overlap, replicate


def test_pairs_are_distinct():
    i, j = edges(np.random.default_rng(10), 12, 11)
    assert set(zip(i, j, strict=True)) == {(a, b) for a in range(12) for b in range(a + 1, 12)}


def test_conditional_expectation_exact_enumeration():
    truth = np.array([1, -1, 1, -1])
    z = np.array([1, -1, 0, 1])
    i, j = np.triu_indices(len(z), 1)
    # Each future local sign has mean q*rho relative to today's common label.
    q, rho, e = 0.7, 0.8, 0.15
    total = 0.0
    for bits in product([-1, 1], repeat=len(z)):
        local = truth * np.array(bits)
        weight = np.prod((1 + q * rho * np.array(bits)) / 2)
        for error, p in ((1, 1 - e), (-1, e)):
            total += weight * p * (0.5 + 0.5 * error * (z[i] * z[j] * local[i] * local[j]).mean())
    assert total == pytest.approx(expectation(q, e, rho, 1, overlap(z, truth)))
    assert overlap(z, truth) == overlap(-z, truth)


def test_oriented_majority():
    for q in (0, 0.3, 0.8, 1):
        val = sum(
            np.sign(sum(bits)) * np.prod((1 + q * np.array(bits)) / 2)
            for bits in product([-1, 1], repeat=3)
        )
        assert val == pytest.approx((3 * q - q**3) / 2)


def test_perfect_recovery_and_cancellation():
    truth = np.array([1, 1, -1, -1])
    i, j = np.triu_indices(4, 1)
    y = truth[i] * truth[j]
    assert overlap(fit(4, [(i, j, y)]), truth) == 1
    assert not fit(4, [(i, j, y), (i, j, -y)]).any()
    assert next(replicate(32, 4, 0, 1, 1))["estimate"] == 1


def test_covariance_excludes_matching_topics():
    from scripts.emergence_un import covariance

    a = np.array([[1, -1, 0], [1, 0, -1]], float)
    # Baseline off-diagonal covariance is 1/2, each row has variance one.
    np.testing.assert_allclose(covariance(np.stack([a, 0.5 * a, -a])), [0.5, 0.25, -0.5])

from itertools import product

import numpy as np
import pytest

from scripts.studies.transfer_calibration import apply, null_values, quadratic, tables
from scripts.un_transfer import sensitivities


def ballots(rng, actors=7, decisions=6):
    x = rng.choice([-1.0, 1.0], (actors, decisions))
    x[0], x[1], x[2] = 1, -1, rng.permutation([1, 1, 1, -1, -1, -1])[:decisions]
    x[rng.integers(3, actors, 3), rng.integers(decisions, size=3)] = np.nan
    return x


@pytest.mark.parametrize("seed", range(3))
def test_quadratic_form_equals_balanced_accuracy(seed):
    rng = np.random.default_rng(seed)
    x, z = ballots(rng), rng.choice([-1, 0, 1], (5, 7)).astype(float)
    a, b, _ = sensitivities(z, x)
    expected = ((a + b) / 2).mean(axis=1)
    assert np.allclose(0.5 + apply(z, quadratic(x)), expected)
    assert np.allclose([0.5 + null_values(k, np.nan_to_num(x)[None])[0] for k in z], expected)


def test_tables_keep_margins_and_absences():
    rng = np.random.default_rng(4)
    x = ballots(rng)
    out = tables(x, 50, rng)
    assert (np.isnan(out) == np.isnan(x)).all()
    assert (np.nansum(out, axis=1) == np.nansum(x, axis=0)).all()
    assert (np.nansum(out, axis=2) == np.nansum(x, axis=1)).all()


def test_tables_are_uniform_over_the_fiber():
    x = np.array([[1, -1, -1], [-1, 1, -1], [-1, -1, 1], [1, 1, -1.0]])
    fiber = [
        t
        for t in product([-1, 1], repeat=12)
        if (np.reshape(t, (4, 3)).sum(0) == x.sum(0)).all()
        and (np.reshape(t, (4, 3)).sum(1) == x.sum(1)).all()
    ]
    # Independent walks, since tables from one call share a hub.
    rng = np.random.default_rng(0)
    draws = [tuple(tables(x, 1, rng)[0].astype(int).ravel()) for _ in range(3000)]
    counts = np.array([draws.count(t) for t in fiber])
    expected = len(draws) / len(fiber)
    assert counts.sum() == len(draws)
    assert ((counts - expected) ** 2 / expected).sum() < 3 * len(fiber)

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


def test_period_index_uses_inclusive_ends_without_subdividing_windows():
    from scripts.studies import cleavage_pilot, un_cleavage
    from scripts.studies.transfer_calibration import period_index

    years = np.arange(1990, 2020)
    np.testing.assert_array_equal(
        period_index(un_cleavage.WINDOWS, years), np.repeat(np.arange(6), 5)
    )
    assert len(np.unique(period_index(un_cleavage.WINDOWS, years, legacy=True))) == 10
    years = [1995, 1996, 1997, 1999, 2000, 2004, 2010, 2011, 2012, 2014]
    indices = period_index(cleavage_pilot.WINDOWS, years)
    np.testing.assert_array_equal(indices, [0, 0, 1, 1, 2, 2, 3, 4, 5, 5])


@pytest.mark.parametrize("legacy", [True, False])
def test_conditional_trade_schedule_is_reversed_unless_replaying_legacy(monkeypatch, legacy):
    from scripts.studies import transfer_calibration as cal

    routes = []
    original = cal.shuffle

    def record(x, pairs, rng):
        routes.append(pairs.copy())
        original(x, pairs, rng)

    monkeypatch.setattr(cal, "shuffle", record)
    rng = np.random.default_rng(924)
    tables(ballots(rng), 10, rng, legacy=legacy)
    assert len(routes) == 2
    assert np.array_equal(routes[0][::-1], routes[1]) == (not legacy)


def test_adaptive_screen_cannot_enter_corrected_assessment():
    from scripts.studies.transfer_calibration import assess

    with pytest.raises(ValueError, match="legacy"):
        assess(None, None, 1, screen=60)


def test_legacy_schedule_can_freeze_all_draws_after_moving_to_hub():
    # Only decisions 0 and 1 can exchange votes. The margins admit two tables.
    # Seed 13 visits that pair on the walk to the hub but the independent
    # legacy schedule misses it. Reversing the original walk must revisit it.
    from scripts.studies.transfer_calibration import summarize_null, tail

    x = np.ones((5, 100))
    x[1] = -1
    x[2, 1] = np.nan
    x[3, 1] = x[4, 0] = -1
    z = np.array([1, -1, 1, -1, 1])
    old = summarize_null(x, 999, np.random.default_rng(13), legacy=True)
    new = summarize_null(x, 999, np.random.default_rng(13))
    assert tail(z, old) == 0.001
    assert 0.4 < tail(z, new) < 0.6

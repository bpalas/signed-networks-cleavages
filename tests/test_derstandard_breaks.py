import numpy as np

from scripts import derstandard_breaks as br


def series(rng, turnover, n=1500, noise=0.05):
    """Camps that a given share of voters redraws before each quarter, seen with error."""
    side, out = rng.choice([-1, 1], n), []
    for share in turnover:
        side = np.where(rng.random(n) < share, rng.choice([-1, 1], n), side)
        error = rng.random((n, 2)) < noise
        z = np.where(error, -side[:, None], side[:, None])
        out.append(z * rng.choice([-1, 1], 2) * (rng.random(n) < 0.7)[:, None])
    return np.stack(out, axis=1).astype(float)


def test_finds_a_planted_break():
    turnover = np.full(10, 0.02)
    turnover[6] = 0.3
    dates, _ = br.analyse(series(np.random.default_rng(1), turnover), np.random.default_rng(2), 300)
    assert dates.loc[dates.effect.idxmax(), "tau"] == 6
    assert dates.set_index("tau")["break"][6]


def test_steady_drift_is_not_a_break():
    found = 0
    for seed in range(20):
        camps = series(np.random.default_rng(seed), np.full(10, 0.05))
        dates, _ = br.analyse(camps, np.random.default_rng(seed + 100), 300)
        found += dates["break"].any()
    assert found <= 3


def test_stable_camps_show_no_change_despite_error():
    camps = series(np.random.default_rng(3), np.zeros(4), n=20000, noise=0.1)
    assert abs(br.changes(camps, np.ones((1, len(camps))))).max() < 0.02

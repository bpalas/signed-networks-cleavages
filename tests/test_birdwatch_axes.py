import numpy as np
import pandas as pd

from scripts.birdwatch_axes import (
    coincidence,
    core,
    dimension,
    factorize,
    held_topic,
    ridge,
    summarize,
)


def planted(rank, seed, raters=120, notes=300, per_note=25):
    rng = np.random.default_rng(seed)
    f, g = rng.normal(size=(raters, rank)), rng.normal(size=(notes, rank))
    u = np.concatenate([rng.choice(raters, per_note, replace=False) for _ in range(notes)])
    n = np.repeat(np.arange(notes), per_note)
    return f, u, n, 0.6 + (f[u] * g[n]).sum(axis=1) + rng.normal(0, 0.3, len(u))


def test_recovers_the_planted_subspace():
    f, u, n, y = planted(2, 0)
    fit = factorize(u, n, y, (120, 300), 2, 0.1, (0.1, 0.1))
    design = np.column_stack([np.ones(120), fit.raters])
    rest = f - design @ np.linalg.lstsq(design, f, rcond=None)[0]
    assert (rest.var(axis=0) < 0.05 * f.var(axis=0)).all()


def test_a_switched_off_axis_gives_back_the_smaller_model():
    _, u, n, y = planted(1, 4)
    one = factorize(u, n, y, (120, 300), 1, 0.1, (0.3,))
    two = factorize(u, n, y, (120, 300), 2, 0.1, (0.3, 1e6))
    assert np.abs(one.predict(u, n) - two.predict(u, n)).max() < 1e-2


def test_rank_gain_stops_at_the_planted_rank():
    for rank in (1, 2):
        _, u, n, y = planted(rank, rank)
        rows = summarize(dimension(u, n, y, (120, 300), 5), u, n, 5)
        assert [r["supported"] for r in rows[:2]] == [True, rank == 2]
        assert rows[2]["gain"] < 0.02 * rows[0]["gain"]


def test_second_axis_transfers_to_new_notes_only_when_planted():
    for rank in (1, 2):
        _, u, n, y = planted(rank, 10 + rank)
        train, test = n < 200, n >= 200
        row, pair = held_topic(
            (u[train], n[train], y[train], (120, 200)),
            (u[test], n[test] - 200, (y[test] > 0.6).astype(float), 100),
            seed=3,
            draws=99,
            splits=3,
        )
        assert (row["p"] <= 0.05 and row["gain_best_single"] > 0) == (rank == 2)
        assert pair.shape[0] == 2


def test_coincidence_uses_only_the_sign_of_positions():
    axes = np.array([[1.0], [2.0], [-1.0]])
    u, n = np.array([0, 1, 2]), np.zeros(3, dtype=int)
    assert coincidence(axes, u, n, np.array([1.0, 1.0, 0.0]), 1)[0] == 1
    assert coincidence(axes, u, n, np.array([1.0, 0.0, 0.0]), 1)[0] == 0.25


def test_core_is_stable():
    rng = np.random.default_rng(1)
    frame = pd.DataFrame(
        {"participantId": rng.integers(60, size=900), "noteId": rng.integers(90, size=900)}
    ).drop_duplicates()
    kept = core(frame.assign(vote=1))
    assert kept.groupby("noteId").size().min() >= 5
    assert kept.groupby("participantId").size().min() >= 10


def test_ridge_matches_the_direct_solution():
    rng = np.random.default_rng(2)
    g, x, y = rng.integers(6, size=80), rng.normal(size=(80, 4)), rng.normal(size=80)
    penalty = [0.1, 0.5, 1.0, 1e6]
    found = ridge(g, 7, x, y, penalty)
    for k in range(7):
        a, b = x[g == k], y[g == k]
        assert np.allclose(found[k], np.linalg.solve(a.T @ a + np.diag(penalty), a.T @ b))

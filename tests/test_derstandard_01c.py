import itertools
import shutil

import numpy as np
import pytest

from scripts import derstandard_01c as run
from scripts import derstandard_01c_data as data


def test_threshold_sweep_matches_direct_forecasts():
    rng = np.random.default_rng(0)
    y = rng.choice([-1, 1], 500).astype("i1")
    tie = rng.choice([-1, 1], 500).astype("i1")
    score = (rng.integers(-120, 121, 500) / 100).astype("f4")
    for t, c in zip(run.GRID, run.threshold_confusions(y, score, tie), strict=True):
        pred = run.forecast(score, tie, np.float32(t))
        np.testing.assert_array_equal(c, run.confusion(y, pred))


def test_metrics_by_hand():
    m = run.metrics(np.array([6, 2, 3, 9]))
    assert m["agree_precision"] == pytest.approx(0.75)
    assert m["conflict_precision"] == pytest.approx(0.75)
    assert m["agree_recall"] == pytest.approx(6 / 9)
    assert m["conflict_recall"] == pytest.approx(9 / 11)
    assert m["accuracy"] == pytest.approx(0.75)
    assert m["mcc"] == pytest.approx((54 - 6) / np.sqrt(8 * 9 * 11 * 12))


def test_selection_respects_recall_and_balance():
    balanced = np.array([50, 20, 20, 50])
    precise_but_blind = np.array([10, 0, 60, 70])
    options = [(None, 0.1, precise_but_blind), (None, 0.0, balanced)]
    assert run.select(options, 0.70) == (None, 0.0)
    assert run.select(options[:1], 0.70) is None


def write_month(folder, month, comments):
    """comments: list of (article, first month, author, topic, [(voter, sign)])."""
    (folder / f"{month:03d}").mkdir(parents=True)
    size = [len(c[4]) for c in comments]
    out = {
        "offset": np.r_[0, np.cumsum(size)],
        "article": [c[0] for c in comments],
        "first": [c[1] for c in comments],
        "author": [c[2] for c in comments],
        "topic": [c[3] for c in comments],
        "voter": [v for c in comments for v, _ in c[4]],
        "sign": [s for c in comments for _, s in c[4]],
    }
    for name, x in out.items():
        np.asarray(x, data.ARRAYS[name]).tofile(data.path(folder, month, name))


def random_months(rng, actors=30):
    months = []
    for m in range(6):
        comments = []
        for c in range(25):
            voters = sorted(rng.choice(actors, rng.integers(1, 5), replace=False))
            article = m * 10 + c % 10
            first = m if m < 3 or c % 10 else 0  # one old article per target month
            comments.append(
                (
                    article,
                    first,
                    int(rng.integers(actors)),
                    int(rng.integers(3)),
                    [(int(v), int(rng.choice([-1, 1]))) for v in voters],
                )
            )
        months.append(comments)
    return months


def dyads(comment, directed):
    _, _, author, _, voted = comment
    if directed:
        return [((v, author), s) for v, s in voted if v != author]
    return [((a, b), s * t) for (a, s), (b, t) in itertools.combinations(voted, 2)]


@pytest.mark.skipif(shutil.which("julia") is None, reason="Julia is not installed")
@pytest.mark.parametrize("directed", [False, True])
def test_kernel_matches_brute_force(tmp_path, monkeypatch, directed):
    rng = np.random.default_rng(3)
    months = random_months(rng)
    for m, comments in enumerate(months):
        write_month(tmp_path / "data", m, comments)
    monkeypatch.setattr(run, "OUT", tmp_path / "data")
    monkeypatch.setattr(run, "MONTHS", 6)
    monkeypatch.setattr(run, "MIN_VOTES", 2)
    universe, panel = run.run_pairs(
        tmp_path / "job", 1, directed=directed, max_pairs=10**6, sample=50, beta=True
    )
    pairs = run.Pairs(tmp_path / "job")

    past = {k for month in months[:3] for c in month for k, _ in dyads(c, directed)}
    target = {}
    for month, comments in enumerate(months[3:], 3):
        for c in comments:
            if c[1] >= 3:
                for k, s in dyads(c, directed):
                    target[k] = target.get(k, 0) + s
    members = set(universe[panel])
    expected = {
        k: np.sign(s)
        for k, s in target.items()
        if s and k not in past and k[0] in members and k[1] in members
    }
    got = {(universe[i], universe[j]): y for i, j, y in zip(pairs.i, pairs.j, pairs.y, strict=True)}
    assert got == expected
    assert pairs.counts["new_signed"] >= len(expected) > 0

    train = {}
    for month in months[:3]:
        for c in month:
            for (a, b), s in dyads(c, directed):
                if a in members and b in members:
                    key = frozenset((a, b))
                    train[key] = train.get(key, 0) + s

    def neighbour(a):
        return {b: np.sign(s) for key, s in train.items() if a in key and s for b in key - {a}}

    for i, j, total, count in zip(pairs.i, pairs.j, pairs.path_sum, pairs.path_n, strict=True):
        x, y = neighbour(universe[i]), neighbour(universe[j])
        common = x.keys() & y.keys()
        assert count == len(common)
        assert total == sum(x[k] * y[k] for k in common)

    for row, article, vote in zip(pairs.who, pairs.article, pairs.vote, strict=True):
        assert vote in (-1, 1) and article >= 30 and row < len(pairs.sample)


def test_matrix_free_axis_matches_the_dense_one():
    rng = np.random.default_rng(1)
    voter, comment = np.nonzero(rng.random((60, 300)) < 0.2)
    sign = rng.choice([-1.0, 1.0], len(voter))
    x = run.centred(voter, sign, comment, 60)
    dense, free = run.covote_matrix(x), run.Covotes(x)
    np.testing.assert_allclose(run.degrees(free), run.degrees(dense), rtol=1e-5)
    for tau in (1.0, None):
        a = run.leading(dense, run.degrees(dense), tau)
        b = run.leading(free, run.degrees(free), tau)
        np.testing.assert_allclose(b * np.sign(a @ b), a, atol=1e-3)

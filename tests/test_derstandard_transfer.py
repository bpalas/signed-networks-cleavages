import shutil

import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_transfer as dt
from scripts import un_transfer as un


def simulate(rng, n=40, comments=300, noise=0.1, density=0.4):
    """Two planted camps, topics with separate comments, threads of two, random authors."""
    side = np.repeat([1, -1], n // 2)
    frames = []
    for topic in dt.TOPICS:
        x = (
            side[:, None]
            * rng.choice([-1, 1], comments)
            * rng.choice([1, -1], (n, comments), p=[1 - noise, noise])
        )
        voter, c = np.nonzero(rng.random(x.shape) < density)
        name = pd.Series(c).astype(str)
        frames.append(
            pd.DataFrame(
                {
                    "comment": topic + "-" + name,
                    "voter": voter,
                    "author": rng.integers(60, size=comments).astype(str)[c],
                    "sign": x[voter, c],
                    "thread": topic + "-" + pd.Series(c // 2).astype(str),
                    "article": topic + "-" + pd.Series(c // 10).astype(str),
                    "topic": topic,
                }
            )
        )
    return pd.concat(frames, ignore_index=True), side


def matrix(votes, n):
    x = votes.assign(c=pd.factorize(votes.comment, sort=True)[0])
    return x.pivot(index="voter", columns="c", values="sign").reindex(range(n)).to_numpy(float)


def test_sparse_versions_match_the_dense_estimators():
    votes, side = simulate(np.random.default_rng(1), comments=60)
    votes = votes[votes.topic == "web"]
    np.testing.assert_allclose(dt.adjacency(votes, 40), un.adjacency(matrix(votes, 40)))
    test = dt.evaluable(votes, side)
    same, diff, valid = un.sensitivities(side[None, :], matrix(test, 40))
    assert valid.all()
    np.testing.assert_allclose(dt.by_comment(test, side)[0], (same + diff)[0] / 2)


def test_partition_recovers_planted_camps():
    votes, side = simulate(np.random.default_rng(2))
    assert abs(dt.partition(votes[votes.topic != "web"], 40) @ side) == 40


def test_flip_influence_matches_recomputation():
    votes, side = simulate(np.random.default_rng(3), comments=40)
    test = dt.evaluable(votes[votes.topic == "web"], side)
    weight = dt.comment_table(test, set())[1].thread.to_numpy()
    flipped = np.tile(side, (40, 1))
    np.fill_diagonal(flipped, -side)
    change = dt.by_comment(test, flipped) @ weight - dt.by_comment(test, side)[0] @ weight
    assert dt.flip_influence(test, side, weight) == pytest.approx(abs(change).max())


def test_threads_weigh_the_same():
    votes = pd.DataFrame(
        {"comment": list("abc"), "thread": ["x", "x", "y"], "article": "1", "author": list("pqr")}
    )
    _, w = dt.comment_table(votes, {"p"})
    np.testing.assert_allclose(w.thread, [0.25, 0.25, 0.5])
    np.testing.assert_allclose(w.new_author, [0, 1 / 3, 2 / 3])


@pytest.mark.skipif(shutil.which("julia") is None, reason="needs julia")
def test_null_path_separates_signal_from_propensities(tmp_path):
    rng = np.random.default_rng(4)
    votes, side = simulate(rng, comments=150)
    signal = dt.evaluable(votes[votes.topic == "web"], side)
    # Votes that depend only on the propensity of each voter and comment.
    p = 1 / (1 + np.exp(-(rng.normal(size=40)[:, None] + rng.normal(size=150))))
    x = np.where(rng.random(p.shape) < p, 1, -1)
    noise = votes[votes.topic == "web"].copy()
    noise["sign"] = x[noise.voter, noise.comment.str.split("-").str[1].astype(int)]
    noise = dt.evaluable(noise, side)
    jobs = [
        (tmp_path / name, v, side, dt.comment_table(v, set())[1], seed)
        for name, v, seed in (("signal", signal, 5), ("noise", noise, 6))
    ]
    results = list(dt.null_paths(jobs, positions=200, sweeps=5))
    for (draws, scores), job in zip(results, jobs, strict=True):
        observed = dt.by_comment(job[1], side)[0]
        np.testing.assert_allclose(scores.score, observed)
        assert draws.w1[draws.observed].item() == pytest.approx(observed @ job[3].thread)
        assert draws.w1.std() > 0
    p_value = [(d.w1 >= d.w1[d.observed].item() - 1e-12).mean() for d, _ in results]
    assert p_value[0] == 1 / 200
    assert p_value[1] > 0.01


def test_load_rejects_a_cache_of_other_months(tmp_path, monkeypatch):
    monkeypatch.setattr(dt, "month", lambda name: pd.DataFrame({"month": [name]}))
    monkeypatch.setattr(dt, "panel", lambda votes: votes)
    first = dt.load(["01_19"], tmp_path)
    pd.testing.assert_frame_equal(dt.load(["01_19"], tmp_path), first)
    with pytest.raises(SystemExit, match="Use another --name"):
        dt.load(["04_19"], tmp_path)
    (tmp_path / "months.json").unlink()
    with pytest.raises(SystemExit, match="unrecorded months"):
        dt.load(["01_19"], tmp_path)

import numpy as np
import pandas as pd
import pytest

from scripts import joint_transfer as jt


def test_single_fit_and_conjunction(monkeypatch):
    x = np.array([[1], [1], [-1], [-1], [np.nan]])
    y = np.array([[1], [1], [-1], [np.nan], [1]])
    train = np.zeros((5, 2))
    calls = []

    def predict(tables):
        assert len(tables) == 1 and tables[0] is train
        calls.append(1)
        return np.array([1, 1, -1, 1, -1])

    def path(z, v, seed):
        np.testing.assert_array_equal(z, [[1, 1, -1]])
        assert v.shape == (3, 1)
        return (np.arange(100) / 100)[:, None], 99 if seed == 10 else 80

    monkeypatch.setattr(jt, "predict", predict)
    monkeypatch.setattr(jt, "path", path)
    row = jt.joint({"a": x, "b": y, "c": train}, ("a", "b"), 10)
    assert calls == [1]
    assert row["both_used"] == row["common"] == 3
    assert row["p"] == row["b_p"] == 0.2
    assert row["a_p"] == 0.01


def test_uninformative_and_empty():
    z = np.array([1, 1, -1])
    frozen, _ = jt.score(z, z[:, None], 1)
    empty, used = jt.score(z, np.ones((3, 2)), 2)
    assert frozen["p"] == empty["p"] == 1
    assert not frozen["informative"] and not used.any()
    assert frozen["score"] == 1 and np.isnan(empty["score"])


def test_tweet_must_be_disjoint():
    data = pd.DataFrame({"tweetId": [1, 1], "layer": ["guns", "migration"]})
    with pytest.raises(ValueError, match="Tweet"):
        jt.bird(data, ("guns", "policing"))


def test_one_note_keeps_all_its_ratings():
    from scripts.joint_selection import sample_notes

    data = pd.DataFrame({"tweetId": [1, 1, 1, 2], "noteId": [10, 10, 11, 12]})
    selected = sample_notes(data, np.random.default_rng(0))
    assert selected.groupby("tweetId").noteId.nunique().tolist() == [1, 1]
    assert selected.equals(data[data.noteId.isin(selected.noteId)])

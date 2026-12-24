import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_persistence as dp


def random_votes(rng, n=12, comments=30):
    x = rng.choice([-1, 0, 1], (n, comments))
    voter, comment = np.nonzero(x)
    return x, pd.DataFrame({"voter": voter, "comment": comment, "sign": x[voter, comment]})


def test_pooled_pairs_match_direct_enumeration():
    rng = np.random.default_rng(1)
    x, votes = random_votes(rng)
    keep = np.triu(rng.random((12, 12)) < 0.6, 1)
    agree, differ = dp.pair_counts(votes, 12)
    side = rng.choice([-1, 1], 12)
    hits = {1: [], -1: []}
    for i, j in zip(*np.nonzero(keep), strict=True):
        for a, b in zip(x[i], x[j], strict=True):
            if a * b:
                hits[a * b].append(side[i] * side[j] == a * b)
    expected = (np.mean(hits[1]) + np.mean(hits[-1])) / 2
    both = keep | keep.T
    assert dp.pooled(side, agree * both, differ * both)[0] == pytest.approx(expected)


def test_shared_marks_only_pairs_with_a_common_comment():
    votes = pd.DataFrame({"voter": [0, 1, 2], "comment": ["a", "a", "b"]})
    old = dp.shared(votes, 3)
    assert old[0, 1] and not old[0, 2] and not old[1, 2]


def test_new_pairs_ignore_old_ones():
    votes = pd.DataFrame({"voter": [0, 1, 2, 3], "comment": "a", "sign": [1, 1, -1, -1]})
    old = np.zeros((4, 4), bool)
    old[0, 1] = old[1, 0] = True
    rate, count = np.arange(4) / 4, np.arange(4)
    row = dp.new_pairs(votes, np.array([1, 1, -1, -1]), rate, count, old, np.random.default_rng(2))
    assert row["new_pairs"] == row["new_observations"] == 5
    assert row["new_score"] == 1


def test_overlap_ignores_labels_and_unknown_camps():
    a = pd.Series([1, 1, -1, 0], index=list("abcd"))
    assert dp.overlap(a, -a, list("abcd")) == 1
    b = pd.Series([1, 1, 1, 1], index=list("abcd"))
    assert dp.overlap(a, b, list("abcd")) == pytest.approx(2 / 3)


def test_decide_needs_both_topics():
    frame = pd.DataFrame(
        {
            "quarter": ["x", "x", "y", "y"],
            "pair": "a+b",
            "p": 0.001,
            "excess": [0.1, 0.1, 0.1, 0.01],
            "score": 0.7,
            "rate_score": 0.5,
            "new_p": 0.001,
        }
    )
    assert dp.decide(frame).passes.tolist() == [True, True, False, False]

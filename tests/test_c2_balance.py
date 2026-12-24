from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.c2_balance import Sample, covotes, metrics, new_covotes, report, sample, select


def test_history_keeps_ties_cross_block_votes_and_previously_seen_tweets():
    rows = [
        (0, 1, 1, 10, 1),
        (0, 2, 1, 10, 1),
        (1, 1, 2, 20, -1),
        (1, 2, 2, 20, 1),
        (0, 3, 3, 30, 1),
        (1, 4, 3, 30, 1),
        (2, 5, 4, 30, 1),
        (2, 6, 4, 30, 1),
        (2, 1, 5, 50, 1),
        (2, 2, 5, 50, 1),
        (2, 3, 6, 60, 1),
        (2, 4, 6, 60, 1),
        (2, 2, 7, 70, -1),
        (2, 3, 7, 70, 1),
        (2, 2, 8, 80, -1),
        (2, 3, 8, 80, 1),
        (2, 2, 9, 90, 1),
        (2, 3, 9, 90, 1),
    ]
    votes = pd.DataFrame(rows, columns=["period", "participantId", "noteId", "tweetId", "vote"])
    assert covotes(votes.iloc[:4]).sign.tolist() == [0]
    assert new_covotes(votes, 2).values.tolist() == [[2, 3, -1]]


def test_score_is_invariant_to_camp_names_and_test_outcomes():
    panel = pd.DataFrame({"z": [1, -1, -1]}, index=list("abc"))
    train = pd.DataFrame({"i": ["a", "b"], "j": ["c", "c"], "sign": [-1, 1]})
    test = pd.DataFrame({"i": ["a", "a"], "j": ["b", "d"], "sign": [1, -1]})
    result = sample(panel, train, test)
    assert result.total == 2 and len(result.y) == 1
    np.testing.assert_allclose(result.score, [-(1 / 36 + 1 / 6) / 2])
    swapped = sample(-panel, train, test.assign(sign=-test.sign))
    np.testing.assert_equal(result.score, swapped.score)
    np.testing.assert_equal(result.predict(0), swapped.predict(0))


def test_validation_threshold_is_frozen_even_if_test_labels_reverse():
    ids = np.arange(4)
    y = np.array([1, 1, -1, -1])
    data = Sample(4, ids, ids + 1, y, np.array([1, -1, -1, 1]), np.array([0.3, 0.2, 0.1, 0]))
    chosen = select(data)
    assert 0.1 <= chosen < 0.2
    test = replace(data, y=-y)
    rows = list(report([("topic", 1, data), ("topic", 2, test)]))
    assert rows[-1]["threshold"] == chosen and rows[-1]["minimum"] == 0
    assert rows[-1]["split"] == "test" and not rows[-1]["passes"]
    assert select(replace(data, original=y)) is None
    assert np.isnan(metrics(y, np.ones(4))["conflict_precision"])


def test_all_models_have_the_same_pairs_and_recover_original_chile_counts():
    docs = Path(__file__).resolve().parents[1] / "docs" / "research"
    rows = pd.read_csv(docs / "experiments" / "01-precision.csv")
    original = pd.read_csv(docs / "c2-precision.csv")
    for (topic, end), group in rows.groupby(["topic", "end"]):
        assert group[["total", "pairs", "agree_actual", "conflict_actual"]].nunique().eq(1).all()
        assert (group.agree_predicted + group.conflict_predicted).equals(group.pairs)
        assert (group.agree_actual + group.conflict_actual).equals(group.pairs)
        for sign, name in [(1, "agree"), (-1, "conflict")]:
            np.testing.assert_allclose(
                group[name + "_correct"] / group[name + "_predicted"],
                group[name + "_precision"],
                atol=1e-6,
            )
            if topic == "birdwatch":
                continue
            old = original[
                (original.topic == topic)
                & (original.start == end - 4)
                & (original.end == end)
                & (original.model == "axis")
                & (original.sign == sign)
            ].iloc[0]
            axis = group[group.model == "axis"].iloc[0]
            assert axis[name + "_correct"] == old.correct
            assert axis[name + "_predicted"] == old.predicted
            assert axis[name + "_actual"] == old.observed

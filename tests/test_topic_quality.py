import numpy as np
import pandas as pd
import pytest

from scripts.topic_quality import audit, score


def test_quality_distinguishes_repeats_ties_and_unclassified():
    data = pd.DataFrame(
        {
            "actor_1": ["a"] * 5,
            "actor_2": ["b", "b", "c", "d", "e"],
            "semester": ["2014-H1", "2015-H1", "2016-H2", "2017-H2", "2026-H1"],
            "macro_topic": ["x", "x", "otro", "no_politico", "x"],
            "n_pos": [1, 0, 3, 1, 1],
            "n_neg": [0, 1, 1, 0, 1],
        }
    )
    table, grouped = audit(data)
    row = table.iloc[0]
    assert (row.interactions, row.other, row.labeled) == (7, 4, 2)
    assert row.pairs_by_topic == row.mixed == row.ties == 1
    assert row.single == 0 and grouped.loc[grouped.j == "b", "semesters"].item() == 2
    with pytest.raises(ValueError, match="duplicate"):
        audit(pd.concat([data, data]))


def test_rare_classes_are_flagged():
    t = pd.DataFrame({"sign": [1, 1, -1], "correct": [True, True, False]})
    assert score(t)["accuracy"] == 0.5 and not score(t)["eligible"]
    assert np.isnan(score(t.iloc[:2])["accuracy"])

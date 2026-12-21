import numpy as np
import pandas as pd
import pytest
from scipy import sparse
from signed_roles import topic_metrics as tm


def test_size_stats_counts_outliers_and_inequality():
    stats = tm.size_stats([0, 0, 0, 1, -1, -1])
    assert stats["clusters"] == 2
    assert stats["unassigned"] == pytest.approx(1 / 3)
    assert stats["largest_share"] == pytest.approx(0.75)
    assert 1 < stats["effective_topics"] < 2


def test_npmi_rewards_words_that_co_occur():
    # Words 0 and 1 always together, word 2 never with them.
    binary = sparse.csc_matrix(np.array([[1, 1, 0], [1, 1, 0], [0, 0, 1], [0, 0, 1]]))
    vocab = {"a": 0, "b": 1, "c": 2}
    scores = tm.npmi({0: ["a", "b"], 1: ["a", "c"]}, binary, vocab)
    assert scores[0] == pytest.approx(1.0)
    assert scores[1] == pytest.approx(-1.0)


def test_diversity_and_profile():
    assert tm.diversity({0: ["a", "b"], 1: ["b", "c"]}) == pytest.approx(0.75)
    profile = tm.term_profile(["Pensión", "kast", "udi", "senaló", "radio"], {"kast"})
    assert profile["name"] == 1 and profile["party"] == 1 and profile["media"] == 1
    assert profile["substantive_words"] == 1 and profile["formula"] == 1
    assert tm.classify(profile, 0.1) == "generico"
    assert tm.classify(profile, 0.5) == "persona"


def test_actor_profile_and_overlap_ignore_outliers():
    edges = pd.DataFrame(
        {
            "topic": [0, 0, 0, 1, 1, -1],
            "from_aid": [1.0, 1.0, 1.0, 1.0, 3.0, 9.0],
            "to_aid": [2.0, 3.0, 2.0, 4.0, 4.0, 9.0],
        }
    )
    profile = tm.actor_profile(edges).set_index("topic")
    assert profile.loc[0, "actors"] == 3 and profile.loc[0, "pairs"] == 2
    assert profile.loc[0, "top_actor_share"] == pytest.approx(1.0)
    overlap = tm.actor_overlap(edges, minimum=1)
    assert overlap.loc[0, "shared"] == 2  # actors 1 and 3
    assert overlap.loc[0, "jaccard"] == pytest.approx(2 / 4)


def test_agreement_is_label_invariant():
    pytest.importorskip("sklearn")  # in the clustering extra, not in CI
    stats = tm.agreement([0, 0, 1, 1, -1], [5, 5, 7, 7, -1])
    assert stats["ari_all"] == pytest.approx(1.0)
    assert stats["outlier_agreement"] == pytest.approx(1.0)

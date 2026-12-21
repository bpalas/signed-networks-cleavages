import numpy as np
import pandas as pd
import pytest

from scripts.audit_edge_topics import agreement, audit, cosine_mean


def test_adjusted_agreement_uses_same_block_and_one_excerpt_per_article():
    docs = pd.DataFrame(
        {
            "fit": [True, True, True, True, True, True, False, True],
            "block": [0, 0, 0, 0, 1, 1, 0, 0],
            "topic": [0, 0, 1, 1, 0, 0, 0, -1],
            "reference": [
                "salud",
                "salud",
                "trabajo",
                "trabajo",
                "salud",
                "trabajo",
                "salud",
                "trabajo",
            ],
        }
    )
    row = agreement(docs)
    assert row["comparisons"] == 3
    assert row["tagged"] == 6
    assert row["agreement"] == pytest.approx(2 / 3)
    assert row["chance"] == pytest.approx(2 / 9)


def test_cohesion_and_actor_dominance_do_not_count_edges_as_documents():
    docs = pd.DataFrame(
        {
            "fit": [True, True, True],
            "period": ["2014H1", "2018H1", "2022H1"],
            "block": [0, 1, 2],
            "reference": ["unknown"] * 3,
            "topic": [0, 0, -1],
        }
    )
    edges = pd.DataFrame(
        {
            "topic": [0, 0, 0, -1],
            "doc": [0, 0, 1, 2],
            "from_aid": [1, 1, 5, 7],
            "to_aid": [2, 3, 6, 1],
        }
    )
    vectors = np.array([[1, 0], [1, 0], [0, 1]], float)
    assert cosine_mean(vectors) == pytest.approx(1 / 3)
    summary, topics, _ = audit(docs, edges, {0: "salud"}, vectors)
    assert summary["coverage"] == pytest.approx(2 / 3)
    assert summary["cohesion"] == pytest.approx(2 / 3)
    assert topics[0]["top_actor"] == 0.5
    assert topics[0]["pairs"] == 3

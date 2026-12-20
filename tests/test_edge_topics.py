import numpy as np
import pandas as pd
import pytest
from signed_roles.builders.edge_topics import corpus, export, fingerprint, training_indices


def test_topic_split_preserves_edge_rows_and_excludes_later_articles(tmp_path):
    edges = pd.DataFrame(
        {
            "edge_row": [15, 42, 37, 64],
            "article_id": ["a", "a", "a", "b"],
            "period": ["2020H1", "2020H1", "2020H1", "2022H2"],
            "text": ["Primera   cita", "Primera cita", "Segunda cita", "Otro texto"],
        }
    )
    docs, mapping = corpus(edges, 0, 42)
    assert len(docs) == 3
    train = training_indices(docs, "2022H1", 100, 5)
    assert len(train) == 1 and docs.loc[train[0], "article_id"] == "a"
    docs = docs.assign(topic=[2, 3, -1], strength=[0.8, 0.7, 0.0], fit=docs.doc.isin(train))
    export(tmp_path, docs, mapping, {2: "uno", 3: "dos"}, {})
    linked = pd.read_parquet(tmp_path / "edge_topics.parquet")
    assert linked.edge_row.tolist() == [15, 37, 42, 64]
    assert linked.topic.tolist() == [2, 3, 2, -1]
    assert linked.fit_article.tolist() == [True, True, True, False]
    assert "text" not in linked
    assert np.isfinite(linked.strength).all()


def test_conflicting_dates_and_cache_boundaries():
    assert fingerprint(["ab", "c"], "cpu") != fingerprint(["a", "bc"], "cpu")
    data = pd.DataFrame(
        {"period": ["1", "2"], "article_id": [1, 1], "text": ["a", "b"], "edge_row": [1, 2]}
    )
    with pytest.raises(ValueError, match="crosses periods"):
        corpus(data, 0, 1)

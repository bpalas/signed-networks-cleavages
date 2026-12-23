import pandas as pd

from scripts.compare_layer_sources import POLICY, POLITICS, groups, taxonomy


def test_taxonomy_uses_the_best_category_above_the_cut():
    scores = pd.DataFrame(0.1, index=range(3), columns=[*POLICY, *POLITICS])
    scores.loc[0, "salud"] = 0.9
    scores.loc[1, "campana"] = 0.8
    assert taxonomy(scores).tolist() == ["salud", "campana", "unknown"]
    assert taxonomy(scores, 0.85).tolist() == ["salud", "unknown", "unknown"]


def test_groups_count_an_actor_once_per_excerpt():
    docs = pd.DataFrame({"doc": [0, 1, 2], "layer": ["a", "a", "b"],
                         "period": ["2014H1", "2018H1", "2022H1"]})  # fmt: skip
    edges = pd.DataFrame({"doc": [0, 0, 1, 2], "from_aid": [1, 1, 3, 1], "to_aid": [2, 3, 4, 9]})
    row = groups(docs, edges, "layer", ["a"]).iloc[0]
    assert (row.documents, row.actors, row.blocks) == (2, 4, 2)
    assert row.top_actor == 1.0
    assert not row.passes


def test_the_filter_needs_thirty_actors_three_blocks_and_low_concentration():
    n = 60
    docs = pd.DataFrame({"doc": range(n), "layer": "a",
                         "period": [("2014H1", "2018H1", "2022H1")[i % 3] for i in range(n)]})  # fmt: skip
    edges = pd.DataFrame({"doc": range(n), "from_aid": range(n), "to_aid": range(100, 100 + n)})
    assert groups(docs, edges, "layer", ["a"]).passes.all()
    edges.loc[:20, "from_aid"] = 0
    assert not groups(docs, edges, "layer", ["a"]).passes.any()

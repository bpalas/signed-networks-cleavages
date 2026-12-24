import pandas as pd

from scripts.audit_chile_corpus import duplicates, named, occurrences


def test_excerpt_occurrences():
    assert occurrences("uno dos uno", "dos") == 1
    assert occurrences("uno dos uno", "uno") == 2
    assert occurrences("uno dos uno", "tres") == 0
    assert occurrences("uno", "") == -1


def test_names_ignore_accents_and_match_whole_words():
    assert named("Habló Muñoz, ayer.", "Ana Muñoz")
    assert not named("Marcela habló", "Marc Rey")


def test_republished_bodies_crossing_blocks_and_partitions():
    articles = pd.DataFrame(
        {
            "article_id": list("abcde"),
            "period": ["2014H1", "2014H2", "2018H1", "2018H1", "2018H1"],
            "title": ["Reforma de pensiones", "Congreso", "Congreso", "Congreso", "Congreso"],
            "body": ["x", "x", "y", "y", ""],
        }
    )
    edges = pd.DataFrame(
        {
            "article_id": ["a", "a"],
            "from_aid": [1, 1],
            "to_aid": [2, 2],
            "sign": [1, 1],
            "act_type": ["apoyo", "apoyo"],
            "evidence_quote": ["q", "q"],
            "to_name": ["n", "m"],
        }
    )
    row = duplicates(edges, articles)
    assert row["identical_edge_records"] == 0
    assert row["repeated_relation_same_quote"] == 1
    assert (row["articles_sharing_a_body"], row["surplus_copies"]) == (4, 2)
    assert row["bodies_crossing_blocks"] == 0
    assert row["bodies_crossing_train_and_held"] == 1
    assert row["articles_in_bodies_crossing_train_and_held"] == 2

import numpy as np
import pandas as pd

from scripts.chile_v5 import aggregate, labels, score, unseen


def test_title_routing():
    titles = pd.Series(
        [
            "AFP",
            "Pensión de vejez",
            "Seguridad pública",
            "Crímenes",
            "AFP y Carabineros",
            None,
            "Congreso",
        ]
    )
    assert list(labels(titles)) == [
        "pensions",
        "pensions",
        "security",
        "security",
        "exclude",
        "exclude",
        "train",
    ]


def test_one_vote_per_article_and_ties_excluded_from_new_pairs():
    data = pd.DataFrame(
        {
            "year": [2014] * 4,
            "layer": ["train"] * 4,
            "i": [1] * 4,
            "j": [2, 2, 2, 3],
            "article_id": [1, 1, 2, 3],
            "sign": [1, 1, -1, 1],
        }
    )
    edges = aggregate(data)
    assert list(edges.j) == [3]
    test = pd.DataFrame({"i": [1, 1, 1], "j": [2, 3, 4]})
    assert list(unseen(test, data, 2014).j) == [4]


def test_balanced_signed_accuracy():
    z = np.array([[1, 1, -1], [-1, -1, 1], [1, 1, 1]])
    np.testing.assert_allclose(score(z, [0, 0, 1], [1, 2, 2], np.array([1, -1, -1])), [1, 1, 0.5])

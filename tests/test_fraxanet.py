import numpy as np
import pandas as pd
import pytest

from scripts.birdwatch_transfer import LAYERS, classify, split
from scripts.fraxanet import points
from scripts.un_transfer import axis
from scripts.vote_replication import axes


def test_no_cross_layer_or_cross_period_tweets():
    data = pd.DataFrame(
        {
            "tweetId": [1, 1, 2, 2, 3, 4],
            "layer": [LAYERS[i] for i in [0, 1, 2, 2, 0, 3]],
            "date": pd.to_datetime(
                [
                    "2021-03-01",
                    "2021-03-02",
                    "2021-03-30",
                    "2021-04-05",
                    "2021-03-31",
                    "2021-04-01",
                ],
                utc=True,
            ),
        }
    )
    train, test = split(data, True)
    assert list(train.tweetId) == [3]
    assert list(test.tweetId) == [4]
    current, _ = split(data, False)
    assert set(current.tweetId) == {2, 3, 4}


def test_mutually_exclusive_reasons():
    notes = pd.DataFrame(
        {
            "misleadingFactualError": [1, 1, 0],
            "misleadingOther": [0, 1, 0],
            "classification": ["MISLEADING", "MISLEADING", "NOT_MISLEADING"],
        }
    )
    assert list(classify(notes)) == ["misleadingFactualError", "multiple", "not_misleading"]


def test_plot_uses_marker_traces_only():
    d = {
        "mode": "markers",
        "hovertemplate": "SAIr=%{x}<br>prop_neg=%{y}",
        "name": "Topic",
        "x": [0.3],
        "y": [0.2],
        "customdata": [["A"]],
        "marker": {"size": [100]},
    }
    assert len(points([d, {"mode": "lines"}], "SAIr", "prop_neg")) == 1
    with pytest.raises(ValueError, match="Ambiguous"):
        points([d, d], "SAIr", "prop_neg")


def test_regularization_can_identify_disconnected_graph():
    a = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 3], [0, 0, 3, 0]], float)
    with pytest.raises(ValueError, match="Unidentified"):
        axes(a)
    np.testing.assert_allclose(axis(a)[:2], 0)
    assert np.linalg.norm(axis(a)[2:]) > 0
    with pytest.raises(ValueError, match="Unidentified"):
        axis(np.sign(a))

import numpy as np
import pandas as pd

from scripts.c2_pairs import classify, evaluate, public


def test_history(tmp_path):
    d = pd.DataFrame(
        [
            ("b", "a", "2014-H1", "otro", 1, 1),
            ("a", "c", "2019-H1", "seguridad", 1, 0),
            ("d", "a", "2022-H1", "otro", 0, 1),
            ("a", "a", "2022-H1", "otro", 1, 0),
            ("a", "e", "2026-H1", "otro", 1, 0),
        ],
        columns=["actor_1", "actor_2", "semester", "macro_topic", "n_pos", "n_neg"],
    )
    path = tmp_path / "d.parquet"
    d.to_parquet(path)
    raw, votes = public(path)
    assert len(raw) == 3 and len(votes) == 2
    assert classify(raw, raw, 2014, 2022).tolist() == ["train", "other_prior", "new"]


def test_paired_scores():
    panel = pd.DataFrame({"z": [1, 1, -1], "centered": [0.1, 0.1, 0.1]})
    test = pd.DataFrame({"i": [0, 0, 0], "j": [1, 2, 3], "sign": [1, -1, 1]})
    draws = np.array([[1, 1, -1], [1, -1, 1]])
    rng = np.random.default_rng(1)
    row = evaluate(panel, draws, test, rng)
    assert row["axis"] == 1 and row["baseline"] == row["delta"] == 0.5
    assert row["pairs"] == 2 and row["coverage"] == 2 / 3
    assert "axis" not in evaluate(panel, draws, test.iloc[:1], rng)

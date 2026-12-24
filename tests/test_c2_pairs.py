import numpy as np
import pandas as pd

from scripts.c2_pairs import classify, evaluate, precision_rows, public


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


def test_precision_uses_forecasts_and_recall_uses_observed_counts():
    panel = pd.DataFrame({"z": [1, 1, 1, -1, -1, -1], "centered": [0.1] * 6})
    test = pd.DataFrame({"i": [0] * 6, "j": [1, 2, 3, 4, 5, 6], "sign": [1, -1, 1, 1, -1, -1]})
    positive, negative, base_pos, base_neg = precision_rows(panel, test, np.random.default_rng(434))
    assert positive["coverage"] == 5 / 6 and positive["accuracy"] == 2 / 5
    assert positive["precision"] == 1 / 2 and positive["recall"] == 1 / 3
    assert negative["precision"] == 1 / 3 and negative["recall"] == 1 / 2
    assert base_pos["precision"] == 3 / 5 and base_pos["recall"] == 1
    assert base_neg["predicted"] == 0 and np.isnan(base_neg["precision"])
    assert base_neg["recall"] == 0 and np.isnan(base_neg["low"])
    assert positive["low"] < positive["precision"] < positive["high"]


def test_precision_empty_panel_has_no_estimate():
    panel = pd.DataFrame({"z": [1], "centered": [0.2]})
    test = pd.DataFrame({"i": [0], "j": [1], "sign": [1]})
    for row in precision_rows(panel, test, np.random.default_rng(1)):
        assert row["pairs"] == 0 and row["coverage"] == 0
        assert all(np.isnan(row[k]) for k in ("precision", "recall", "accuracy", "low", "high"))


def test_published_counts_recover_original_balanced_accuracy():
    from pathlib import Path

    docs = Path(__file__).resolve().parents[1] / "docs" / "research"
    original = (
        pd.read_csv(docs / "c2-public.csv")
        .query("group=='new'")
        .set_index(["start", "end", "topic"])
    )
    table = pd.read_csv(docs / "c2-precision.csv")
    assert len(original) == 6 and len(table) == 24
    for key, part in table.groupby(["start", "end", "topic", "model"]):
        row = original.loc[key[:3]]
        assert set(part.sign) == {1, -1}
        assert part.predicted.sum() == part.observed.sum() == row.pairs
        assert (part.total == row.total).all()
        assert (part.pairs == row.pairs).all()
        np.testing.assert_allclose(part.precision, part.correct / part.predicted, atol=1e-6)
        np.testing.assert_allclose(part.accuracy, part.correct.sum() / row.pairs, atol=1e-6)
        assert abs((part.correct / part.observed).mean() - row[key[3]]) < 1e-6

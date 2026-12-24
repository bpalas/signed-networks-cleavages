import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_subjects as ds
from tests.test_derstandard_war import simulate


def test_coherence_is_high_only_for_a_separate_division():
    rng = np.random.default_rng(7)
    base = np.repeat([-1, 1], 40)

    def votes(camp, name):
        data = simulate(rng, camp, name, 800)
        return data.assign(voter=data.voter.str[1:].astype(int))

    general = votes(base, "g")
    same = ds.coherence(votes(base, "a"), general, 80, rng, size=2000)
    other = ds.coherence(votes(rng.permutation(base), "b"), general, 80, rng, size=2000)
    assert abs(same["coherence"]) < 0.1 and other["coherence"] > 0.4


def table(advantage, coherence):
    n = len(advantage)
    return pd.DataFrame(
        {
            "window": [f"{2013 + i % 5}S1" for i in range(n)],
            "subject": [f"s{i % 20}" for i in range(n)],
            "advantage": advantage,
            "low": np.asarray(advantage) - 0.02,
            "coherence": coherence,
            "negative": np.random.default_rng(1).random(n),
        }
    )


def test_summary_applies_the_fixed_rules():
    rng = np.random.default_rng(8)
    x = rng.random(100) * 0.2
    good = ds.summarise(table(x, x + rng.normal(0, 0.02, 100)), rng)
    assert good["repeats"] and good["anticipated"]
    bad = ds.summarise(table(x * 0.3, rng.random(100)), rng)
    assert not bad["repeats"] and not bad["anticipated"]


def test_windows_read_the_right_semesters(tmp_path):
    pytest.importorskip("duckdb")
    article = pd.DataFrame(
        {
            "Article_Id": [1, 2, 3], "Timestamp": [10, 20, 30],
            "Topic_1": ["inland", "international", "sport"],
            "Topic_2": ["schule", "asien", "x"],
            "Topic_3": [None, "china", None],
        }
    )
    (tmp_path / "articles/year=2013").mkdir(parents=True)
    article.to_parquet(tmp_path / "articles/year=2013/part.parquet")
    for m in range(1, 13):
        ids = [f"c{m}-{a}-{i}" for a in (1, 2, 3) for i in range(60)]
        art = [a for a in (1, 2, 3) for _ in range(60)]
        folder = f"year=2013/month={m:02d}"
        for name in ("votes", "comments"):
            (tmp_path / name / folder).mkdir(parents=True)
        # Test articles get new identifiers through an offset article only in the second half.
        pd.DataFrame(
            {"Comment_Id": ids, "Article_Id": art, "Origin_Parent_Id": ids, "Author_Id": "z"}
        ).to_parquet(tmp_path / "comments" / folder / "part.parquet")
        pd.DataFrame(
            {"Comment_Id": ids * 2, "Voter_Id": ["a"] * 180 + ["b"] * 180, "Pos": 1, "Neg": 0}
        ).to_parquet(tmp_path / "votes" / folder / "part.parquet")
    train, test = ds.window(tmp_path, 0)
    assert len(train) == 6 * 120 * 2 and set(train.subject) == {
        "inland:schule",
        "international:china",
    }
    assert len(test) == 0  # every article was already seen in training

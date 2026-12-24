import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_war_axis as wa
from tests.test_derstandard_war import simulate


def votes(rng, camp, subject, prefix):
    data = simulate(rng, camp, subject, 600, prefix=prefix)
    data["voter"] = data.voter.str[1:].astype(int)
    return data.assign(subject=subject)


@pytest.mark.parametrize(
    ("special", "reading"),
    [(["war"], "own division"), (wa.SUBJECTS, "usual specialisation"), ([], "none")],
)
def test_reading_of_planted_divisions(special, reading):
    rng = np.random.default_rng(5)
    base = np.repeat([-1, 1], 40)
    camp = {s: rng.permutation(base) if s in special else base for s in [*wa.SUBJECTS, "general"]}
    train = pd.concat([votes(rng, z, s, "a") for s, z in camp.items()])
    test = pd.concat([votes(rng, z, s, "b") for s, z in camp.items()])
    runs = [wa.advantage(train, test, s, 80, rng, size=2000, draws=3) for s in wa.SUBJECTS]
    assert wa.decide(*map(list, zip(*runs, strict=True)))[1] == reading


def test_correlation_separates_same_and_independent_axes():
    rng = np.random.default_rng(6)
    x, y = rng.standard_normal((2, 2000))

    def noisy(z):
        return [z + rng.standard_normal(2000), -z + rng.standard_normal(2000)]

    assert wa.correlation(noisy(x), noisy(x), rng)["correlation"] == pytest.approx(1, abs=0.1)
    assert wa.correlation(noisy(x), noisy(y), rng)["correlation"] < 0.15


def test_subject_assignment():
    a = pd.DataFrame(
        [
            ("international", "europa", "ukraine", "international,I;ukraine,U"),
            ("international", "amerika", "usa", "international,I;usa,U"),
            ("inland", "bildung", None, "inland,I;bildung,B"),
            ("inland", "bildung", None, "inland,I;bildung,B;coronavirus,C"),
            ("inland", "parteien", None, "inland,I;parteien,P"),
            ("sport", None, None, "sport,S"),
        ],
        columns=["Topic_1", "Topic_2", "Topic_3", "Topic_Labels"],
    )
    assert list(wa.subjects(a)) == ["war", "usa", "bildung", "", "general", ""]

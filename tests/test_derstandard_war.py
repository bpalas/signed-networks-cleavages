import numpy as np
import pandas as pd
import pytest

from scripts import derstandard_war as war
from scripts.derstandard_transfer import adjacency
from scripts.un_transfer import axis, side


def simulate(rng, camp, name, comments, noise=0.1, prefix=""):
    """Votes on comments that appeal to one of two camps."""
    rows, key = [], prefix + name
    for c in range(comments):
        lean = rng.choice([-1, 1])
        for v in rng.choice(len(camp), 8, replace=False):
            s = lean * camp[v] * (1 if rng.random() > noise else -1)
            rows.append(
                (
                    f"{key}{c}",
                    f"v{v:03d}",
                    f"a{c % 50}",
                    s,
                    f"{key}t{c // 2}",
                    f"{key}p{c // 10}",
                    name,
                )
            )
    return pd.DataFrame(
        rows, columns=["comment", "voter", "author", "sign", "thread", "article", "set"]
    )


@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(war, "MIN_VOTES", 5)
    monkeypatch.setattr(war, "DRAWS", 3)
    monkeypatch.setattr(war, "panel", lambda votes: np.sort(votes.voter.unique()))


@pytest.mark.parametrize(
    ("source", "reading"), [("covid", "reappears"), ("inland", "older politics")]
)
def test_recovers_planted_reading(small, source, reading):
    rng = np.random.default_rng(1)
    camp = {k: rng.permutation(np.repeat([-1, 1], 40)) for k in ("covid", "inland")}
    train = pd.concat(
        [simulate(rng, camp["covid"], "covid", 400), simulate(rng, camp["inland"], "inland", 900)]
    )
    test = pd.concat(
        [
            simulate(rng, camp[source], "war", 400, prefix="t"),
            simulate(rng, camp["inland"], "other_international", 400, prefix="t"),
            simulate(rng, camp["inland"], "inland", 400, prefix="t"),
        ]
    )
    _, summary = war.experiment(train, test)
    assert summary.reading.item() == reading


def test_same_division_gives_no_difference(small):
    rng = np.random.default_rng(2)
    camp = rng.permutation(np.repeat([-1, 1], 40))
    train = pd.concat([simulate(rng, camp, "covid", 400), simulate(rng, camp, "inland", 900)])
    test = pd.concat([simulate(rng, camp, k, 400, prefix="t") for k in war.SETS])
    assert war.experiment(train, test)[1].reading.item() == "no clear difference"


def test_camps_match_dense_axis():
    rng = np.random.default_rng(3)
    votes = simulate(rng, np.repeat([-1, 1], 20), "x", 300)
    votes["voter"] = pd.factorize(votes.voter, sort=True)[0]
    a, b = war.camps(votes, 40), side(axis(adjacency(votes, 40)))
    assert abs((a * b).sum()) == 40


def test_groups_are_disjoint_and_prefer_war():
    votes = pd.DataFrame(
        {
            "topic": ["international", "international", "inland", "inland", "panorama", "sport"],
            "war": [True, False, False, True, False, False],
            "covid": [False, True, True, False, True, False],
        }
    )
    expected = ["war", "other_international", "covid", "inland", "covid", ""]
    assert list(war.group(votes)) == expected

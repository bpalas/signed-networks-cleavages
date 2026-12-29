"""The planted votes follow the stated law and the rule answers known cases."""

from itertools import product

import numpy as np
import pytest
from signed_roles.plant import plant

from scripts.studies import identification as study

NAN = np.nan


def tables(votes):
    """Every table with the same participation and margins."""
    where = np.argwhere(np.isfinite(votes))
    for values in product([-1.0, 1.0], repeat=len(where)):
        x = np.full(votes.shape, NAN)
        x[tuple(where.T)] = values
        if all(np.array_equal(np.nansum(x, k), np.nansum(votes, k)) for k in (0, 1)):
            yield x


@pytest.mark.parametrize("theta", [0.0, 2.0])
def test_the_sampler_follows_its_law(theta):
    votes = np.array([[1, -1, 1], [-1, 1, -1], [1, -1, NAN], [-1, 1, 1.0]])
    camps = np.array([[1, 1, -1, -1], [1, 1, -1, -1], [1, -1, 1, -1]])
    space = list(tables(votes))
    law = np.array(
        [np.prod(np.cosh(theta / 4 * (camps.T * np.nan_to_num(x)).sum(axis=0))) for x in space]
    )
    law /= law.sum()
    rng, seen, x = np.random.default_rng(1), np.zeros(len(space)), votes
    for _ in range(6000):
        x = plant(x, camps, theta, rng, sweeps=2)
        seen[[np.array_equal(x, y, equal_nan=True) for y in space]] += 1
    assert seen.sum() == 6000 and len(space) > 3
    assert np.abs(seen / 6000 - law).max() < 0.03


def test_participation_and_margins_survive():
    rng = np.random.default_rng(2)
    votes = np.where(rng.random((30, 12)) < 0.8, rng.choice([-1.0, 1.0], (30, 12)), NAN)
    x = plant(votes, rng.choice([-1, 1], (12, 30)), 3.0, rng)
    assert np.array_equal(np.isnan(x), np.isnan(votes))
    for k in (0, 1):
        assert np.array_equal(np.nansum(x, k), np.nansum(votes, k))
    assert not np.array_equal(x, votes, equal_nan=True)


def origin(rng, people=40, decisions=25):
    topics = tuple("abcdef")
    camps = np.repeat([1, -1], people // 2)
    names = [(p, t) for p in ("prior", "origin", "test") for t in topics]
    votes = {k: rng.permuted(np.tile(camps, (decisions, 1)), axis=1).T * 1.0 for k in names}
    return topics, study.Origin(2000, votes, camps)


def test_the_rule_accepts_a_shared_division_and_rejects_the_others():
    rng = np.random.default_rng(3)
    topics, source = origin(rng)
    found = {}
    for name, theta in (("tendencies", 0.0), ("stable", 3.0), ("mixed", 3.0)):
        votes, follow = study.scenario(name, theta, topics, source, rng)
        rows = study.family(topics, votes, 5, 200)
        for r in rows:
            true = {r["first"], r["second"]} <= follow
            found.setdefault((name, true), []).append(r["p"] <= 0.05 and r["excess"] > 0)
    assert np.mean(found["stable", True]) == 1 and np.mean(found["mixed", True]) == 1
    assert np.mean(found["tendencies", False]) < 0.2
    assert len(found["mixed", True]) == 3


def test_a_single_table_never_counts_as_evidence():
    topics, source = origin(np.random.default_rng(4))
    still = np.triu(np.ones((40, 6))) * 2 - 1  # nested votes admit no other table
    votes = source.tables | {("test", "a"): still}
    rows = study.family(topics, votes, 5, 100)
    alone = [r for r in rows if r["first"] == "a"]
    assert len(alone) == 5 and all(r["p"] == 1 and not r["mobile"] for r in alone)


def test_the_unrelated_division_keeps_the_sizes():
    camps = np.repeat([1, -1], [4, 5])
    w = study.unrelated(camps, np.random.default_rng(6))
    u, v = camps - camps.mean(), w - w.mean()
    assert w.sum() == camps.sum() and (u @ v) ** 2 / (u @ u) ** 2 <= 0.05

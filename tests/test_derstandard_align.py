import numpy as np
import pytest

pytest.importorskip("duckdb")

from scripts.derstandard_align import (
    excess,
    groups,
    index_pairs,
    matching,
    moved,
    relations,
    sai,
)


def forum(seed, people=200, votes=60_000, signal=0.35):
    rng = np.random.default_rng(seed)
    side = rng.choice([-1, 1], people, p=[0.4, 0.6])
    u, v = rng.integers(people, size=(2, votes))
    u, v = u[u != v], v[u != v]
    neg = (rng.random(len(u)) < 0.4 - signal * side[u] * side[v]).astype(int)
    return side, u, v, 1 - neg, neg


def test_recovers_planted_groups_and_alignment():
    side, u, v, pos, neg = forum(0)
    z = groups(relations(*index_pairs(u, v, 200), pos, neg, 200))
    assert moved(z, side) < 0.02
    assert sai(z, u, v, pos, neg)[0] > 0.6


def test_no_alignment_for_unrelated_groups_or_individual_rates():
    side, u, v, pos, neg = forum(1)
    other = np.random.default_rng(9).permutation(side)
    assert abs(sai(other, u, v, pos, neg)[0]) < 0.05
    rng = np.random.default_rng(2)
    harsh = rng.uniform(0.05, 0.45, 200)
    neg = (rng.random(len(u)) < harsh[u] + harsh[v] - 0.05).astype(int)
    z = np.where(harsh > np.median(harsh), 1.0, -1.0)
    assert abs(sai(z, u, v, 1 - neg, neg)[1]) < 0.02


def test_closed_form_matches_shuffling():
    side, u, v, pos, neg = forum(3, votes=4000)
    rng = np.random.default_rng(4)
    same = side[u] == side[v]
    draws = [(m := rng.permutation(neg))[same].sum() + (1 - m)[~same].sum() for _ in range(400)]
    observed = neg[same].sum() + pos[~same].sum()
    assert sai(side.astype(float), u, v, pos, neg)[0] == pytest.approx(
        1 - observed / np.mean(draws), abs=0.003
    )


def test_ties_need_three_votes():
    w = relations(
        *index_pairs(np.array([0, 1, 2]), np.array([1, 0, 3]), 4), np.full(3, 2), np.zeros(3), 4
    )
    assert w[0, 1] == 1 and w[2, 3] == 0


def test_rate_adjusted_ties_find_camps_despite_harsh_people():
    side, u, v, _, _ = forum(5)
    rng = np.random.default_rng(6)
    harsh = rng.uniform(-0.15, 0.15, 200)
    neg = (rng.random(len(u)) < 0.4 + harsh[u] + harsh[v] - 0.08 * side[u] * side[v]).astype(int)
    z = groups(excess(*index_pairs(u, v, 200), u, v, 1 - neg, neg, 200))
    assert moved(z, side) < 0.1


def test_matching_is_half_for_unrelated_lines_and_one_for_the_same():
    side = np.repeat([1.0, -1.0, 0.0], [600, 300, 100])
    assert matching(side, -side) == (1, 900)
    assert matching(np.random.default_rng(7).permutation(side), side)[0] < 0.56

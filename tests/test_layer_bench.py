"""Metrics, sampling and time order of the quick layer bench."""

import numpy as np
import pytest

from scripts import layer_bench as bench


def brute(y, score, w=None):
    w = np.ones(len(y)) if w is None else w
    total = hits = 0.0
    for a in np.flatnonzero(y > 0):
        for b in np.flatnonzero(y < 0):
            total += w[a] * w[b]
            hits += w[a] * w[b] * ((score[a] > score[b]) + 0.5 * (score[a] == score[b]))
    return hits / total


def test_auc_matches_brute_force_with_ties_and_weights():
    rng = np.random.default_rng(1)
    y = rng.choice([-1, 1], 60)
    score = rng.integers(0, 6, 60).astype(float)
    w = rng.exponential(size=(3, 60))
    assert bench.auc(y, score) == pytest.approx(brute(y, score))
    assert bench.auc(y, score, w) == pytest.approx([brute(y, score, v) for v in w])


def test_average_precision_and_report():
    y = np.array([-1, 1, -1, 1])
    assert bench.average_precision(y, np.array([0.0, 1, 2, 3])) == pytest.approx((1 + 2 / 3) / 2)
    # A constant score cannot beat the share of conflicts.
    assert bench.average_precision(y, np.zeros(4)) == pytest.approx(0.5)
    r = bench.report(6, 1, 2, 3)
    assert r["precision_agree"] == pytest.approx(6 / 7)
    assert r["precision_conflict"] == pytest.approx(3 / 5)
    assert r["balanced_accuracy"] == pytest.approx((6 / 8 + 3 / 4) / 2)
    assert r["mcc"] == pytest.approx((6 * 3 - 1 * 2) / np.sqrt(7 * 8 * 4 * 5))
    # Without conflict forecasts the precision counts as zero.
    assert bench.report(8, 2, 0, 0)["precision_conflict"] == 0


def test_best_cut_is_the_best_quantile():
    rng = np.random.default_rng(2)
    y = rng.choice([-1, 1], 400, p=[0.3, 0.7])
    score = y + rng.normal(0, 1.5, 400)
    cuts = np.unique(np.quantile(score, np.linspace(0, 1, 201)))
    values = [bench.report(*bench.confusion(y, score, c))["f1_macro"] for c in cuts]
    assert bench.best_cut(y, score) == cuts[np.argmax(values)]


def layer(camp, flip, items, rng, offset=0):
    """Half of the actors vote on each item. Each vote follows the camp except with prob. flip."""
    n = len(camp)
    item, actor = np.nonzero(rng.random((items, n)) < 0.5)
    side = rng.choice([-1, 1], items)
    noise = np.where(rng.random(len(item)) < flip, -1, 1)
    sign = (camp[actor] * side[item] * noise).astype(np.int8)
    return bench.Votes(item + offset, actor, sign, (item + offset) // 3)


def test_sample_keeps_whole_groups():
    rng = np.random.default_rng(3)
    votes = layer(np.ones(20), 0.2, 90, rng)
    part = bench.sample(votes, 200, rng)
    assert 200 <= len(part) < 200 + 3 * 20
    for g in np.unique(part.group):
        assert (part.group == g).sum() == (votes.group == g).sum()


OPTIONS = {"budget": 600, "limit": None, "centre": True, "minimum": 20}


def test_shared_camps_transfer_and_crossed_camps_do_not():
    rng = np.random.default_rng(4)
    a, b = np.repeat([-1, 1], 40), np.tile([-1, 1], 40)
    camps = {"x": a, "y": a, "z": a, "odd": b}
    now = {k: layer(c, 0.2, 60, rng) for k, c in camps.items()}
    after = {k: layer(c, 0.2, 9, rng) for k, c in camps.items()}
    _, cells = bench.transition(now, after, rng=rng, **OPTIONS)
    assert cells["x"]["axes"]["y"] > 0.6
    assert cells["x"]["axes"]["without_x"] > 0.6
    assert abs(cells["x"]["axes"]["odd"] - 0.5) < 0.06
    assert cells["odd"]["axes"]["odd"] > 0.6


def test_scores_ignore_the_signs_of_the_next_window():
    rng = np.random.default_rng(5)
    camp = np.repeat([-1, 1], 40)
    now = {k: layer(camp, 0.2, 60, rng) for k in "xyz"}
    after = {k: layer(camp, 0.4, 9, rng) for k in "xyz"}
    swap = np.where(after["x"].actor % 2, -1, 1)
    other = after | {"x": bench.replace(after["x"], sign=(after["x"].sign * swap).astype(np.int8))}
    results = [
        bench.transition(now, part, rng=np.random.default_rng(0), **OPTIONS)[1]["x"]
        for part in (after, other)
    ]
    maps = [
        {(i, j): s for i, j, s in zip(c["i"], c["j"], c["scores"]["all"], strict=True)}
        for c in results
    ]
    common = maps[0].keys() & maps[1].keys()
    assert len(common) > 100
    assert all(maps[0][k] == maps[1][k] for k in common)

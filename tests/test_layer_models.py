"""Perturbations, block features and time order of the classifier comparison."""

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("xgboost")
pytest.importorskip("sklearn")

from scripts import layer_bench as bench
from scripts import layer_models as models


def layer(camp, flip, items, rng):
    item, actor = np.nonzero(rng.random((items, len(camp))) < 0.5)
    side = rng.choice([-1, 1], items)
    noise = np.where(rng.random(len(item)) < flip, -1, 1)
    return bench.Votes(item, actor, (camp[actor] * side[item] * noise).astype(np.int8), item // 3)


def edges(rng, n=300):
    """Signed edges coded as items with two votes, in the order of the Chilean loader."""
    ends = np.array([rng.choice(20, 2, replace=False) for _ in range(n)])
    item = np.tile(np.arange(n), 2)
    sign = np.r_[np.ones(n), rng.choice([-1, 1], n)].astype(np.int8)
    return bench.Votes(item, ends.T.ravel(), sign, item // 2)


def test_block_features_match_brute_force():
    rng = np.random.default_rng(1)
    s = rng.normal(size=(12, 12)) * (rng.random((12, 12)) < 0.7)
    s = np.triu(s, 1) + np.triu(s, 1).T
    group = rng.integers(0, 3, 12)
    result = models.blocks(s, group)
    for i in range(12):
        for j in range(i + 1, 12):
            net = size = 0.0
            for a in range(12):
                for b in range(a + 1, 12):
                    same = sorted((group[a], group[b])) == sorted((group[i], group[j]))
                    if same and (a, b) != (i, j):
                        net, size = net + s[a, b], size + abs(s[a, b])
            assert result[i, j] == pytest.approx(net / max(size, 1e-6), abs=1e-6)


def test_perturbations_change_what_they_say():
    rng = np.random.default_rng(2)
    now = {k: layer(np.repeat([-1, 1], 20), 0.1, 90, rng) for k in "xy"}
    now["y"] = bench.replace(now["y"], group=now["y"].group + 100, item=now["y"].item + 1000)
    flipped = models.perturb(now, "flip", 0.2, True, rng)
    share = np.mean(flipped["x"].sign != now["x"].sign)
    assert 0.12 < share < 0.28
    dropped = models.perturb(now, "drop", 0.5, True, rng)
    assert 0.4 < len(dropped["x"]) / len(now["x"]) < 0.6
    mixed = models.perturb(now, "topics", 1, True, rng)
    assert sum(map(len, mixed.values())) == sum(map(len, now.values()))
    owners = [set(v.group) for v in mixed.values()]
    assert not owners[0] & owners[1]


def test_an_edge_is_flipped_or_dropped_as_a_unit():
    rng = np.random.default_rng(3)
    votes = edges(rng)
    before = pd.Series(votes.sign).groupby(votes.item).prod()
    flipped = models.perturb({"x": votes}, "flip", 0.3, False, rng)["x"]
    after = pd.Series(flipped.sign).groupby(flipped.item).prod()
    assert 0.2 < (before != after).mean() < 0.4
    dropped = models.perturb({"x": votes}, "drop", 0.3, False, rng)["x"]
    assert set(np.bincount(dropped.item)) <= {0, 2}


def table(rng, n=300):
    x = pd.DataFrame(rng.normal(size=(n, len(models.FEATURES))), columns=models.FEATURES)
    y = np.where(x["past"] + rng.normal(0, 1, n) > -0.5, 1, -1)
    return x.assign(y=y, target="x", i=np.arange(n) % 40, j=40 + np.arange(n) % 37)


def test_forecasts_do_not_read_the_labels_of_their_own_window():
    rng = np.random.default_rng(4)
    data = [(str(t), table(rng)) for t in range(4)]
    config = models.FAMILIES["logistic"]["features base"]
    chosen = dict.fromkeys(models.FAMILIES, config)
    first = list(models.forecasts(data, chosen, 2))
    data[3] = ("3", data[3][1].assign(y=-data[3][1].y))
    second = list(models.forecasts(data, chosen, 2))
    assert [f[0] for f in first] == ["2", "3"]
    np.testing.assert_allclose(first[1][2]["blend"], second[1][2]["blend"])
    assert first[1][3] == second[1][3]
    # The configurations are chosen before the first test window.
    assert 1 + models.folds(data) == 2

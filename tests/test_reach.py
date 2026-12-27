import numpy as np
import pandas as pd
import pytest
from scipy import stats

from scripts import layer_bench as bench
from scripts import (
    reach,
    reach_camps,
    reach_change,
    reach_core,
    reach_sides,
    reach_steps,
    reach_years,
)


@pytest.fixture
def origin():
    """Needs scikit-learn, which the base installation does not bring."""
    pytest.importorskip("sklearn")
    from scripts import reach_origin

    return reach_origin


def planted(strength, seed=0, n=300, items=2500):
    """Votes of two camps. Each item has few voters, so many pairs share no neighbour."""
    rng = np.random.default_rng(seed)
    camp = rng.choice([-1, 1], n)
    item = np.repeat(np.arange(items), 2)
    actor = rng.integers(0, n, len(item))
    side = np.repeat(rng.choice([-1, 1], items), 2)
    loyal = rng.random(len(item)) < strength
    sign = np.where(loyal, camp[actor] * side, rng.choice([-1, 1], len(item)))
    votes = bench.Votes(item, actor, sign.astype(np.int8), item)
    return camp, votes, np.arange(n)


def far_auc(strength, seed=0):
    camp, votes, panel = planted(strength, seed)
    signed, count = reach.covotes(votes, panel)
    linked = (count > 0).astype(np.float32)
    y = np.where(camp[:, None] == camp, 1, -1)
    rng = np.random.default_rng(1)
    out = reach.evaluate(
        reach.scores(reach.centred(signed, count), count), count > 0, linked @ linked, linked.sum(axis=0) > 0, y,
        np.ones((1, len(panel))), rng,
    )  # fmt: skip
    return {(b, m): a for b, m, *_, a in out[0]}


def test_the_axis_reaches_pairs_without_neighbours_only_when_there_are_camps():
    camps = far_auc(0.8)
    assert camps["0", "two"] == 0.5
    assert camps["0", "axis"] > 0.9
    noise = [far_auc(0.0, seed)["0", "axis"] for seed in range(20)]
    assert abs(np.mean(noise) - 0.5) < 0.01


def test_mean_common_neighbours_matches_the_matrix_product():
    _, votes, panel = planted(1.0)
    count = reach.covotes(votes, panel)[1]
    linked = (count > 0).astype(float)
    both = (linked @ linked)[np.triu_indices(len(panel), 1)]
    np.testing.assert_allclose(reach.common_mean(count), both.mean())


def test_hidden_votes_reach_the_level_without_reading_signs():
    _, votes, panel = planted(1.0)
    u = np.random.default_rng(2).random(len(votes))
    share = reach.share_kept(votes, panel, u, 0.3)
    flipped = bench.Votes(votes.item, votes.actor, -votes.sign, votes.group)
    assert share == reach.share_kept(flipped, panel, u, 0.3)
    got = reach.common_mean(reach.covotes(votes, panel, u < share)[1])
    assert abs(got - 0.3) < 0.03


def dense(loyalty, seed=0, n=240, items=80):
    """Everybody votes on everything. Loyal votes follow the camp and the others are random."""
    rng = np.random.default_rng(seed)
    camp, side = rng.choice([-1, 1], n), rng.choice([-1, 1], items)
    votes = np.where(rng.random((items, n)) < loyalty, side[:, None] * camp, 0)
    votes = np.where(votes == 0, rng.choice([-1, 1], (items, n)), votes).astype(np.float32)
    signed = votes.T @ votes
    count = np.full((n, n), items, np.float32)
    np.fill_diagonal(signed, 0)
    np.fill_diagonal(count, 0)
    return camp, signed, count


def test_the_periphery_is_only_seen_through_a_few_relations_with_the_core():
    _, signed, count = dense(0.5)
    core = np.arange(240) < 120
    s, seen = reach_core.observe(signed, count, core, 6, np.random.default_rng(0))
    assert seen[~core][:, ~core].sum() == 0
    assert (seen[~core].sum(axis=1) == 6).all()
    np.testing.assert_allclose(s, s.T)
    assert (s[seen == 0] == 0).all()


def test_a_single_encounter_agrees_as_often_as_the_pair():
    count = np.full((200, 200), 10, np.float32)
    signed = np.full((200, 200), 4, np.float32)  # 7 of 10 common votes agree
    for m in (count, signed):
        np.fill_diagonal(m, 0)
    core = np.arange(200) < 100
    s = reach_core.observe(signed, count, core, 100, np.random.default_rng(1))[0]
    edge = s[~core][:, core]
    assert abs((edge > 0).mean() - 0.7) < 0.02
    np.testing.assert_allclose(edge[edge > 0], 1 - 0.4, atol=1e-5)


def core_auc(loyalty, seed):
    camp, signed, count = dense(loyalty, seed)
    rng = np.random.default_rng(seed)
    core = np.zeros(240, bool)
    core[rng.permutation(240)[:120]] = True
    s, seen = reach_core.observe(signed, count, core, 5, rng)
    y = np.where(camp[:, None] == camp, 1, -1)
    out = reach.evaluate(
        reach.scores(s, seen), np.zeros_like(seen, bool), seen @ seen, ~core, y,
        np.ones((1, 240)), rng,
    )  # fmt: skip
    return {(b, m): a for b, m, *_, a in out[0]}


def test_the_axis_of_the_core_places_strangers_only_when_there_are_camps():
    camps = [core_auc(0.8, seed)["0", "axis"] for seed in range(5)]
    noise = [core_auc(0.0, seed)["0", "axis"] for seed in range(20)]
    assert np.mean(camps) > 0.75
    assert abs(np.mean(noise) - 0.5) < 0.01


def relations(kind, trait, rng, items=60):
    """Agreements minus disagreements of every pair over a new set of items."""
    if kind == "tendencies":  # each one agrees more or less with whoever it meets
        chance = 1 / (1 + np.exp(-(trait[:, None] + trait)))
        signed = np.triu(2.0 * rng.binomial(items, chance) - items, 1)
        return (signed + signed.T).astype(np.float32)
    side = rng.choice([-1, 1], (items, 1))
    votes = np.where(rng.random((items, len(trait))) < 0.75, side * trait, -side * trait)
    signed = (votes.T @ votes).astype(np.float32)
    np.fill_diagonal(signed, 0)
    return signed


def gain(origin, kind, seed, n=240):
    """What the axis adds to the individual tendencies when it predicts new items."""
    rng, out = np.random.default_rng(seed), []
    count = 60 * (1 - np.eye(n, dtype=np.float32))
    for window in range(4):
        trait = rng.normal(0.3, 0.8, n) if kind == "tendencies" else rng.choice([-1, 1], n)
        core = np.zeros(n, bool)
        core[rng.permutation(n)[: n // 2]] = True
        s, seen = reach_core.observe(relations(kind, trait, rng), count, core, 10, rng)
        y = np.sign(relations(kind, trait, rng))
        kept = reach.evaluate(
            reach.scores(s, seen), np.zeros((n, n), bool), seen @ seen, ~core, y,
            np.ones((1, n)), rng, {},
        )[2]  # fmt: skip
        out += [k.assign(window=window, topic="a", draw=0, level=1) for k in kept]
    table = origin.gains(pd.concat(out, ignore_index=True), scopes=["every"])
    return table.set_index("what").value["axis over actor"]


def test_individual_tendencies_alone_leave_nothing_for_the_axis(origin):
    assert abs(np.mean([gain(origin, "tendencies", seed) for seed in range(4)])) < 0.005


def test_camps_leave_something_for_the_axis_beyond_individual_tendencies(origin):
    assert np.mean([gain(origin, "camps", seed) for seed in range(2)]) > 0.1


def test_a_perfect_axis_shows_whether_the_comparison_could_see_anything(origin):
    d = pd.DataFrame({"bin": ["0", "0", "10+"], "y": [1, -1, 1], "axis": [-0.2, 0.4, 9.0]})
    np.testing.assert_allclose(origin.perfect(d).axis, [0.3, -0.3, 9.0])


def test_models_are_fitted_on_earlier_windows_only(origin):
    rng, names = np.random.default_rng(0), [*origin.ACTOR, "two", "three", "axis"]
    d = pd.DataFrame(rng.normal(size=(600, len(names))), columns=names)
    d = d.assign(window=np.repeat(range(3), 200), topic="a", draw=0, level=1)
    d["y"] = np.where(d.axis + rng.normal(size=600) > 0, 1, -1)

    def change(flipped, window):
        """How much the forecast of a window moves when the signs of another one are flipped."""
        other = d.assign(y=d.y.where(d.window != flipped, -d.y))
        found = [origin.forecast(x, []) for x in (d, other)]
        a, b = (t["actor + axis"][t.window == window].to_numpy() for t in found)
        return np.abs(a - b).max()

    assert change(flipped=2, window=2) == change(flipped=2, window=1) == 0
    assert change(flipped=1, window=2) > 0.1


def test_dropping_votes_reaches_the_same_number_of_common_votes():
    _, votes, panel = planted(0.0, items=8_000)
    before = reach_years.common_votes(votes, panel)
    share = reach_years.share_for(before / 3, before)
    kept = reach_years.thin(votes, share, np.random.default_rng(0))
    assert abs(reach_years.common_votes(kept, panel) / before - 1 / 3) < 0.03
    assert reach_years.share_for(2 * before, before) == 1


def test_camps_coincide_with_the_groups_that_make_them_and_not_with_shuffled_ones():
    rng = np.random.default_rng(0)
    camp, signed, count = dense(0.8)
    found, second = reach_camps.side(reach.centred(signed, count))
    group = np.where(camp > 0, "a", "b").astype(object)
    group[:40] = None  # without a group
    assert reach_camps.compare(found, group, rng)["adjusted"] > 0.95
    assert abs(reach_camps.compare(found, rng.permutation(group), rng)["adjusted"]) < 0.2
    assert second < 0.5


def test_long_paths_over_the_same_matrix_end_in_the_axis():
    camp, signed, count = dense(0.8)
    found = reach_steps.scores(reach.centred(signed, count), count)
    up = np.triu_indices(len(camp), 1)

    def likeness(name):
        return np.corrcoef(found[name][up], found["axis"][up])[0, 1]

    assert likeness("nine") > 0.999
    assert likeness("nine") >= likeness("three") > likeness("two")


def test_a_chain_of_four_joins_its_ends_in_three_steps():
    count = np.zeros((6, 6), np.float32)
    for a, b in [(0, 1), (1, 2), (2, 3), (4, 5)]:  # a chain and a separate couple
        count[a, b] = count[b, a] = 1
    # Without common neighbours: 0 and 3, and the eight pairs between the chain and the couple.
    assert reach_steps.strangers(count) == (9, 1)


def test_what_is_left_of_three_steps_is_a_second_division_when_there_is_one():
    up = np.triu_indices(240, 1)
    _, signed, count = dense(0.8)
    second, more, also = dense(0.7, seed=1)

    def left(signed, count):
        found = reach_steps.scores(reach.centred(signed, count), count)["rest"][up]
        return bench.auc(np.where((second[:, None] == second)[up], 1, -1), found)

    assert left(signed + more, count + also) > 0.95
    assert abs(left(signed, count) - 0.5) < 0.05


def test_the_interval_counts_who_decides_the_weight_of_each_cell():
    rng = np.random.default_rng(0)
    actors = np.array([[a, b] for a in range(30) for b in range(a)])
    w = rng.exponential(size=(400, 30))
    w = w[:, actors[:, 0]] * w[:, actors[:, 1]]
    # In one cell a single actor holds every conflict and is always placed right. In the other one
    # the conflicts are spread and the forecast is random.
    one = np.where(actors[:, 0] == 29, -1, 1)
    two = np.where(rng.random(len(actors)) < 0.1, -1, 1)
    cells = [reach.resample(one, one.astype(float), w)]
    cells.append(reach.resample(two, rng.random(len(actors)), w))
    fixed = np.mean([c[0] for c in cells], axis=0)
    assert reach.pooled(cells).std() > 1.2 * fixed.std()


def test_the_tables_use_that_interval():
    rng = np.random.default_rng(0)
    auc, weight = rng.normal(0.6, 0.05, (6, reach.REPS)), rng.exponential(size=(6, reach.REPS))
    boot = np.stack([auc, weight], axis=1)
    rows = [(window, "a", 0, 1, "0", "axis", 50, 50, 0.6) for window in range(6)]
    got = reach.summarise("x", rows, boot, ["axis"], []).iloc[0]
    np.testing.assert_allclose([got.low, got.high], np.quantile(reach.pooled(boot), [0.025, 0.975]))


def test_with_equal_weights_the_interval_between_windows_is_the_classic_one():
    gap = np.random.default_rng(0).normal(1, 2, 8)
    got = reach.between_windows(gap, np.ones(8), np.arange(8))
    low, high = stats.t.interval(0.95, 7, gap.mean(), stats.sem(gap))
    np.testing.assert_allclose([got["window_low"], got["window_high"]], [low, high])
    assert (got["windows"], got["windows_above"]) == (8, (gap > 0).sum())


def test_relations_made_only_of_tendencies_leave_nothing_to_divide():
    rng = np.random.default_rng(0)
    own = rng.normal(size=200)
    seen = np.triu(rng.random((200, 200)) < 0.5, 1)
    seen = (seen + seen.T).astype(np.float32)
    s = (own[:, None] + own) * seen
    left = reach_change.without_tendency(s, seen)
    assert np.square(left).sum() < 0.01 * np.square(s).sum()


def half_year(camp, items, seed):
    """Six topics where everybody votes. Half of the votes follow the camp."""
    rng, topics = np.random.default_rng(seed), []
    for _ in range(6):
        side = rng.choice([-1, 1], (items, 1))
        loyal = rng.random((items, len(camp))) < 0.5
        votes = np.where(loyal, side * camp, rng.choice([-1, 1], loyal.shape)).astype(np.float32)
        topics.append(votes.T @ votes * (1 - np.eye(len(camp), dtype=np.float32)))
    count = items * (1 - np.eye(len(camp), dtype=np.float32))
    return np.stack(topics), np.repeat(count[None], 6, axis=0)


def test_a_noisy_axis_is_not_taken_for_another_division():
    rng = np.random.default_rng(0)
    camp, other = rng.choice([-1, 1], (2, 300))
    votes = {60: half_year(camp, 40, 1), 0: half_year(camp, 1, 2), 6: half_year(other, 1, 3)}
    found = pd.DataFrame(reach_change.division(votes))
    found = found.pivot(index="train", columns="what", values="value")
    same, another = found.loc["2013S1"], found.loc["2013S2"]
    assert same["like 2018"] < 0.9
    assert abs(same["like 2018"] - same["like 2018 if the same"]) < 0.05
    assert another["like 2018"] < another["like 2018 if the same"] - 0.3


def test_the_change_is_dated_where_it_was_planted():
    rng, rows = np.random.default_rng(0), []
    for m in range(12, 108):
        level = 0.55 if m < 32 else 0.75 if m < 78 else 0.65  # September 2015 and July 2019
        for topic in reach_change.TOPICS:
            draws = np.stack([level + rng.normal(0, 0.01, reach.REPS), np.ones(reach.REPS)])
            name = reach_change.month_name(m)
            row = ("month", name, topic, 1, 0, name, "axis", 100, 100, level, draws)
            rows += [row, (*row[:6], "division", *row[7:])]
    cells = reach_change.table(rows)[1]
    found = pd.DataFrame(reach_change.dates(cells, rng, reach_change.RANGES))
    found = found.set_index(["part", "what"])
    assert found.train["rise", "axis"] == "2015-09"
    assert found.train["fall", "axis"] == "2019-07"
    assert abs(found.value["rise", "axis"] - 0.2) < 1e-9


def test_a_comment_is_divided_with_two_votes_of_each_sign_and_a_fifth_in_the_minority():
    votes = {0: [1, 1, -1], 1: [1, 1, -1, -1], 2: [-1] * 9 + [1] * 2, 3: [1] * 8 + [-1] * 2}
    comment = np.repeat(list(votes), [len(v) for v in votes.values()])
    kept = reach_sides.divided(comment, np.concatenate(list(votes.values())))
    assert set(comment[kept]) == {1, 3}


def test_people_who_vote_alike_are_told_from_those_with_a_looser_side():
    rng, camp = np.random.default_rng(0), np.repeat([1, -1], 30)
    loyal = np.where(
        np.arange(60) % 30 < 5, 0.995, 0.75
    )  # five of each side almost always follow it
    side = rng.choice([-1, 1], (400, 1))
    votes = np.where(rng.random((400, 60)) < loyal, side * camp, -side * camp).astype(np.float32)
    signed, count = votes.T @ votes, np.full((60, 60), 400, np.float32)
    assert np.flatnonzero(reach_sides.alike(signed, count).any(axis=0)).tolist() == [
        *range(5), *range(30, 35)
    ]  # fmt: skip
    clear = reach_sides.first(reach_sides.clearness(signed, count), 10)
    assert np.flatnonzero(clear).tolist() == [*range(5), *range(30, 35)]
    found = reach_sides.sides(signed, count)
    assert (found["larger side"], found["smaller side"]) == (30, 30)
    assert found["agree inside"] > 0.6
    assert found["agree across"] < 0.4


def test_kinds_of_pairs_split_the_forecast_of_everybody(monkeypatch):
    rng, camp = np.random.default_rng(0), np.repeat([1, -1], 60)
    signed = np.zeros((6, 120, 120), np.float32)
    for k in range(6):
        side = rng.choice([-1, 1], (60, 1))
        votes = np.where(rng.random((60, 120)) < 0.7, side * camp, -side * camp)
        votes = (votes * (rng.random((60, 120)) < 0.15)).astype(np.float32)
        signed[k] = votes.T @ votes
    count = (signed != 0).astype(np.float32) * 3
    monkeypatch.setattr(reach_change, "covotes", lambda months, panel: (signed, count))
    masks = reach_sides.kinds({"them": np.arange(120) % 2 == 0})
    assert (sum(m.astype(int) for m in masks.values()) == 1).all()  # every pair in one kind
    everybody = {"all": np.ones((120, 120), bool)}
    rows = reach_sides.by_pair(0, np.arange(120), everybody | masks)
    whole = reach_change.month(0, np.arange(120))
    same = [r for r in rows if r[5] == "all"]
    assert [r[2:5] + r[6:10] for r in same] == [r[2:5] + r[6:10] for r in whole] and same
    names = ["topic", "level", "kind", "model", "agree", "conflict"]
    cases = pd.DataFrame([(*r[2:4], *r[5:9]) for r in rows], columns=names)
    cases = cases.pivot(index=["topic", "level", "model"], columns="kind")
    for sign in ("agree", "conflict"):
        assert (cases[sign].drop(columns="all").sum(axis=1) == cases[sign]["all"]).all()


def test_real_strangers_are_only_those_who_never_met(monkeypatch):
    _, signed, count = dense(0.8, n=60)
    met = np.triu(np.random.default_rng(0).random((7, 60, 60)) < 0.15, 1)
    met = met | met.transpose(0, 2, 1)  # six topics and what is outside of them

    def covotes(months, panel):
        kept = met[:6] if months[0] == 0 else np.ones((6, 1, 1))  # later on, everybody meets
        return [(x * kept).astype(np.float32) for x in (signed, count)]

    monkeypatch.setattr(reach_change, "activity", lambda months: np.ones(60))
    monkeypatch.setattr(reach_change, "covotes", covotes)
    monkeypatch.setattr(reach_change, "ever_met", lambda months, panel: met.any(axis=0))
    found = reach_change.table(reach_change.never_met(0))[0].set_index("what")
    strangers = np.triu(~met.any(axis=0) & (signed != 0), 1).sum()
    assert found.pairs["axis"] == len(reach_change.TOPICS) * strangers
    assert found.value["axis"] > 0.9


def test_a_common_vote_outside_the_topics_also_counts_as_having_met(monkeypatch):
    # Three comments of two votes each: without a topic, on an old article, and a normal one.
    month = {"offset": [0, 2, 4, 6], "voter": [0, 1, 2, 3, 4, 5], "sign": [1, -1, 1, 1, 1, 1]}
    month |= {"topic": [-1, 0, 0], "first": [6, 5, 6]}
    monkeypatch.setattr(reach_change, "read", lambda folder, m, name: np.array(month[name]))
    pairs = {"topics": reach_change.covotes([6], np.arange(6))[1].sum(axis=0) > 0}
    pairs["any"] = reach_change.ever_met([6], np.arange(6))
    found = {k: np.argwhere(np.triu(v, 1)).tolist() for k, v in pairs.items()}
    assert found == {"topics": [[4, 5]], "any": [[0, 1], [2, 3], [4, 5]]}

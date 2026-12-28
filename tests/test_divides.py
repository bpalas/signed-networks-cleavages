import numpy as np
import pandas as pd
import pytest

from scripts import divides
from scripts import layer_bench as bench


def window(rng, side, strength, articles, first=0):
    """Every article takes one direction, which each side follows with the strength given."""
    turn = rng.choice([-1, 1], articles)
    mean = np.sqrt(strength) * np.outer(turn, side)
    vote = np.where(rng.random(mean.shape) < (1 + mean) / 2, 1, -1)
    article, person = np.nonzero(rng.random(mean.shape) < 0.7)
    sign = vote[article, person].astype(np.int8)
    return bench.Votes(article + first, person, sign, article + first)


@pytest.fixture(scope="module")
def known():
    """Two windows: the strength falls by a third and one person in ten changes side."""
    rng = np.random.default_rng(3)
    side = np.repeat([1.0, -1.0], 60)
    other = np.where(np.arange(120) % 10 == 0, -side, side)
    groups = window(rng, side, 0.3, 240), window(rng, other, 0.2, 240, first=1000)
    return divides.moments(groups, np.arange(120), splits=2)


def test_recovers_strength_and_sides_apart(known):
    found = divides.change(known)
    assert found["strength_from"] == pytest.approx(0.3, abs=0.03)
    assert found["factor"] == pytest.approx(2 / 3, abs=0.1)
    # With a tenth on the other side the likeness is 0.8, and its square is what they share.
    assert found["kept"] == pytest.approx(0.64, abs=0.06)
    assert found["kept_high"] < 0.8


def test_a_window_against_itself_keeps_everything(known):
    assert divides.kept(known)[0, 0, 0] == pytest.approx(1)
    assert divides.change(known, 0, 0)["factor"] == pytest.approx(1)


def test_one_article_does_not_feed_two_edges():
    """Ten comments of an article share sides that no other article has, so nothing lasts."""
    rng = np.random.default_rng(11)
    side = rng.choice([-1.0, 1.0], (12, 60)).repeat(10, axis=0)
    mean = 0.8 * rng.choice([-1, 1], (120, 1)) * side
    vote = np.where(rng.random(mean.shape) < (1 + mean) / 2, 1, -1).astype(np.int8)
    comment, person = np.nonzero(np.ones(vote.shape))
    votes = bench.Votes(comment, person, vote[comment, person], comment // 10)
    alone = bench.Votes(comment, person, vote[comment, person], comment)
    right, wrong = (divides.moments([v], np.arange(60), 4)[0, 0, 0] for v in (votes, alone))
    assert abs(right) < 2e-4
    assert wrong > 5e-4


def test_the_error_is_the_real_spread():
    """Some articles divide much more than others, as in the real votes."""
    draws, side = [], np.repeat([1.0, -1.0], 30)
    for seed in range(40):
        rng = np.random.default_rng(100 + seed)
        heat = [rng.gamma(0.5, 0.6, (120, 1)).clip(0, 1) for _ in range(2)]
        votes = [window(rng, side, h, 120, 1000 * k) for k, h in enumerate(heat)]
        draws.append(divides.change(divides.moments(votes, np.arange(60))))
    found = pd.DataFrame(draws)
    assert 0.7 < divides.noise(found).mean() / np.log(found.factor).std() < 1.4


def test_noise_is_not_a_change():
    rng = np.random.default_rng(5)
    side = np.repeat([1.0, -1.0], 40)
    votes = divides.halves(window(rng, side, 0.3, 400))
    found = divides.change(divides.moments(votes, np.arange(80), splits=2))
    assert found["factor_low"] < 1 < found["factor_high"]
    assert found["kept"] == pytest.approx(1, abs=0.05)


def test_without_a_division_there_is_no_answer():
    rng = np.random.default_rng(7)
    votes = [window(rng, np.zeros(60), 0, 90, first=k) for k in (0, 1000)]
    assert "factor" not in divides.change(divides.moments(votes, np.arange(60)))


def test_halves_alternate_blocks_and_share_no_article():
    votes = window(np.random.default_rng(1), np.ones(10), 0.2, 200)
    first, second = (np.unique(v.group) for v in divides.halves(votes))
    assert not set(first) & set(second)
    assert abs(len(first) - len(second)) < 10
    assert (np.diff(first) > 1).sum() == divides.FOLDS - 1
    first, second = (np.unique(v.group) for v in divides.halves(votes, divides.INSIDE["agenda"]))
    assert first.max() < second.min()


@pytest.mark.parametrize(
    ("low", "high", "both", "answer"),
    [
        (-0.1, 0.1, True, "stable"),
        (0.3, 0.5, True, "changes"),
        (-0.5, -0.3, True, "changes"),
        (-0.3, 0.1, True, "unknown"),
        (0.0, 0.5, True, "unknown"),
    ],
)
def test_reading_of_the_strength(low, high, both, answer):
    assert divides.reading(low, high, np.log(divides.LEAST_KEPT), both) == answer


def test_reading_of_the_sides():
    found = [divides.reading(*x, 0.8, False) for x in ((0.9, 1.1), (0.5, 0.7), (0.7, 0.9))]
    assert found == ["stable", "changes", "unknown"]


def test_congress_follows_people_across_parties(tmp_path, monkeypatch):
    monkeypatch.setattr(divides, "DATA_RAW", tmp_path)
    (tmp_path / "voteview").mkdir()
    tables = {
        "members": pd.DataFrame(
            {
                "chamber": ["Senate", "Senate", "Senate", "President", "Senate"],
                "icpsr": [1, 2, 90002, 99, 5],
                "bioguide_id": ["A000001", "B000002", "B000002", None, None],
            }
        ),
        "rollcalls": pd.DataFrame(
            {"rollnumber": [1, 2, 3], "date": ["1900-01-02", "1900-01-02", "1900-01-05"]}
        ),
        "votes": pd.DataFrame(
            {
                "rollnumber": [1, 1, 1, 1, 2, 2, 2, 3, 3, 3],
                "icpsr": [1, 2, 99, 5, 1, 2, 5, 1, 90002, 5],
                "cast_code": [1, 6, 1, 9, 1, 1, 1, 6, 3, 1],
            }
        ),
    }
    for kind, table in tables.items():
        table.to_csv(tmp_path / "voteview" / divides.file("S", 7, kind), index=False)
    votes = divides.congress("S", 7)
    # The unanimous vote, the president and those who did not vote are out.
    assert votes.item.tolist() == [1, 1, 3, 3, 3]
    assert votes.group.tolist() == [1, 1, 2, 2, 2]
    assert votes.sign.tolist() == [1, -1, -1, 1, 1]
    assert votes.actor[1] == votes.actor[3] == ord("B") * 10**6 + 2
    assert votes.actor[4] == -5


def test_summary_only_compares_neighbours():
    names = [divides.year_name(a) for a in divides.START]
    pairs = [(names[0], names[1]), (names[0], names[5]), (names[1], names[2])]
    d = pd.DataFrame(pairs, columns=["from", "to"]).assign(system="derstandard", kind="change")
    assert len(divides.neighbours(d)) == 2
    assert len(divides.neighbours(d.assign(system="un"))) == 3
    assert divides.neighbours(d.assign(kind="topics")).empty


def test_resampling_keeps_blocks_whole(monkeypatch):
    monkeypatch.setattr(divides, "DRAWS", 200)
    d = pd.Series([0.0, 0.0, 1.0, 1.0])
    value, low, high = divides.resampled(d, pd.Series([1, 1, 2, 2]), np.mean)
    assert (value, low, high) == (0.5, 0, 1)


def test_common_people_need_votes_in_every_group():
    def votes(*actor):
        zero = np.zeros(len(actor), int)
        return bench.Votes(np.arange(len(actor)), np.array(actor), zero + 1, zero)

    groups = votes(1, 1, 2, 2, 3, 3, 3), votes(1, 1, 1, 2, 3, 3), votes(3, 3, 1, 1)
    assert divides.common(groups, 2).tolist() == [1, 3]
    assert divides.common(groups[:1], 2, most=1).tolist() == [3]


@pytest.fixture
def chamber(tmp_path, monkeypatch):
    """Five congresses of the same 40 people. In the last one, four of them are on the other side."""
    monkeypatch.setattr(divides, "DATA_RAW", tmp_path)
    (tmp_path / "voteview").mkdir()
    rng, side = np.random.default_rng(8), np.repeat([1.0, -1.0], 20)
    name = {"icpsr": np.arange(40), "bioguide_id": [f"A{k:06d}" for k in range(40)]}
    days = pd.date_range("1900-01-01", periods=80)
    for n in range(1, 6):
        now = np.where((np.arange(40) % 10 == 0) & (n == 5), -side, side)
        votes = window(rng, now, 0.3, 240)
        tables = {
            "members": pd.DataFrame(name).assign(chamber="Senate"),
            "rollcalls": pd.DataFrame({"rollnumber": np.arange(240), "date": days.repeat(3)}),
            "votes": pd.DataFrame({"rollnumber": votes.item, "icpsr": votes.actor}).assign(
                cast_code=np.where(votes.sign > 0, 1, 6)
            ),
        }
        for kind, table in tables.items():
            table.to_csv(tmp_path / "voteview" / divides.file("S", n, kind), index=False)


def test_a_flip_shows_at_its_distance_and_date(chamber):
    far = pd.DataFrame(divides.congress_distances(("S", 1))).set_index("years")
    assert far["from"].unique().tolist() == [1789]
    assert far.people.unique().tolist() == [40]
    assert far.kept[2] == pytest.approx(1, abs=0.12)
    assert far.kept[4] == pytest.approx(1, abs=0.12)
    assert far.kept[8] == pytest.approx(0.64, abs=0.12)
    last = divides.congress_change(("S", "change", 4))
    assert (last["from"], last["to"], last["articles_to"]) == ("1795", "1797", 80)
    assert last["kept"] == pytest.approx(0.64, abs=0.12)
    inside = divides.congress_change(("S", "agenda", 5))
    assert (inside["from"], inside["to"], inside["articles_from"]) == ("1797", "1797", 40)
    assert inside["kept"] == pytest.approx(1, abs=0.2)


def table(log, error, **columns):
    wide = divides.MARGIN * error
    factor = {"factor": log, "factor_low": log - wide, "factor_high": log + wide}
    return pd.DataFrame({k: np.exp(v) for k, v in factor.items()} | columns)


def test_every_change_gets_its_cell_and_the_agenda_counts():
    kept = {"kept_low": [0.9, 0.5, 0.9, 0.5, 0.7], "kept_high": [1, 0.7, 1, 0.7, 0.9]}
    d = table(np.log([1, 1, 2, 0.5, 1.3]), 0.05, strength_from=0.3, kind="change", **kept)
    alone = divides.placed(d)
    assert alone.cell.tolist() == [*divides.CELLS.values(), "undetermined"]
    assert alone.sure.tolist() == [False, False, True, True, True]
    # A typical swing of 0.3 between the halves of a window leaves only the large changes.
    halves = table(np.array([-0.3, 0.3]), 0.05, strength_from=0.3, kind="agenda")
    found = divides.placed(pd.concat([d, halves], ignore_index=True))
    large = ["activation or weakening", "joint transformation"]
    assert found.cell[:5].tolist() == ["undetermined"] * 2 + large + ["undetermined"]
    assert found.sure[:5].tolist() == [False, False, True, True, False]
    assert found.factor_high[6] == pytest.approx(halves.factor_high[1])


def test_eras_split_the_history_of_a_chamber():
    years = ["1789", "1865", "1867", "1931", "1933", "1987"]
    d = pd.DataFrame({"from": years, "strength_from": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]})
    d = d.assign(kept=[0.5, 0.7, 0.8, 1.0, 0.9, 0.9], sure=[False, True, True, True, False, False])
    found = divides.eras(d).set_index("since")
    assert found.changes.tolist() == [2, 2, 2]
    assert found.sure.tolist() == [1, 2, 0]
    assert found.kept.tolist() == pytest.approx([0.6, 0.9, 0.9])
    assert found.kept_then[1789] == pytest.approx(0.7)


def test_changes_without_an_answer_say_why():
    d = pd.DataFrame({"kind": "change", "strength_from": [0.1, np.nan]})
    d[["factor", "factor_low", "factor_high", "kept_low", "kept_high"]] = np.nan
    found = divides.placed(d)
    assert found.cell.tolist() == ["no division", "few data"]
    assert not found.sure.any()


def test_swing_leaves_the_error_out():
    rng = np.random.default_rng(9)
    log = rng.normal(0, np.hypot(0.2, 0.1), 40_000)
    assert divides.swing(table(log, 0.1)) == pytest.approx(0.2**2 / 2, rel=0.05)
    assert divides.swing(table(rng.normal(0, 0.1, 40_000), 0.1)) == pytest.approx(0, abs=1e-3)


def test_wear_and_the_effect_of_strength_and_jump():
    rng = np.random.default_rng(10)
    first, log = rng.uniform(0.1, 0.5, 500), rng.normal(0, 0.3, 500)
    strength = {"strength_from": first, "strength_to": first * np.exp(log)}
    weak = table(log, 0.1, **strength)
    weak = weak.assign(kept=1 - 0.05 / divides.weaker(weak) + rng.normal(0, 0.02, 500))
    assert divides.by_strength(weak) > 0.5
    assert abs(divides.by_jump(weak)) < 0.15
    # Two topics with opposite relations inside, although the stronger one keeps more.
    topics = pd.DataFrame({"topic": [*"aaabbb"], "strength_from": [1, 2, 3, 7, 8, 9]})
    topics["kept"] = [3, 2, 1, 9, 8, 7]
    assert divides.by_strength(topics) > 0.4
    assert divides.inside_topics(topics) == pytest.approx(-1)
    jumpy = weak.assign(kept=1 - np.abs(log))
    assert divides.by_jump(jumpy) < -0.9
    found = divides.thirds(weak).set_index(["by", "third"])
    assert found.kept["strength"].is_monotonic_increasing
    assert found.value["jump", "low"] < 1.1
    assert found.value["jump", "high"] > 1.3
    years = pd.DataFrame({"years": [2, 2, 8, 8], "kept": [0.9, 1.0, 0.7, 0.8]})
    assert divides.wear(years) == pytest.approx(0.2)
    assert divides.alike(table(np.log([0.7, 0.9, 1.2, 1.4]), 0.1)).index.tolist() == [1, 2]

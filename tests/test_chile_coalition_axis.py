import numpy as np
import pandas as pd
import pytest

from scripts import chile_coalition_axis as ca


def table(rows):
    columns = ["aid", "period", "evidence", "party", "coalition", "pole", "gov", "in_office"]
    frame = pd.DataFrame(rows, columns=columns)
    return frame.rename(columns={"gov": "coalition_in_government"})


LABELS = table(
    [
        (1, "2014H1", "fechada", "A", "X", "izquierda", 1, 0),
        (2, "2014H1", "extendida", "B", "X", "izquierda", 1, 0),
        (3, "2014H1", "fechada", "IND", None, None, None, 1),
        (1, "2014H2", "fechada", "A", "X", "izquierda", 1, 0),
        (2, "2014H2", "fechada", "B", "Y", "izquierda", 0, 0),
        (3, "2014H2", "fechada", "IND", None, None, None, 0),
    ]
)


def test_labels_follow_the_half_year_of_the_article():
    i, j, period = np.array([1, 1, 1]), np.array([2, 2, 3]), ["2014H1", "2014H2", "2014H1"]

    def same(sample, version):
        return list(ca.same_label(ca.label_codes(LABELS, sample)[version], i, j, period))

    assert same("main", "coalition") == [1, -1, 0]
    assert same("main", "pole") == [1, 1, 0]
    assert same("dated", "coalition") == [0, -1, 0]
    # An independent minister counts as government only in this variant.
    assert same("main", "government") == [1, -1, 0]
    assert same("office", "government") == [1, -1, 1]


def test_an_absent_actor_or_half_year_is_unknown():
    codes = ca.label_codes(LABELS[LABELS.aid != 3], "main")["coalition"]
    i, j = np.array([1, 9, 1, 1]), np.array([9, 2, 2, 2])
    assert list(ca.same_label(codes, i, j, ["2014H1", "2014H1", "2030H1", "2014H1"])) == [0, 0, 0, 1]
    # The pivot leaves an empty cell where an actor has no row in a half-year.
    gap = ca.label_codes(LABELS.drop(index=4), "main")["coalition"]
    assert list(ca.same_label(gap, i[:1], np.array([2]), ["2014H2"])) == [0]
    assert list(ca.same_label(codes.iloc[:0], i, j, ["2014H1"] * 4)) == [0] * 4


def test_one_vote_per_pair_and_ties_give_no_forecast():
    rows = pd.DataFrame(
        {
            "i": [0, 0, 0, 1, 1],
            "j": [1, 1, 1, 2, 2],
            "article": [0, 1, 2, 0, 1],
            "sign": [1, 1, -1, 1, -1],
            "dated": True,
        }
    )
    for s in ("main", "dated", "office"):
        for v in ca.VERSIONS:
            rows[f"{s}_{v}"] = [1, 1, -1, 1, -1]
    c = ca.cell(rows)
    assert list(ca.majority(c, c.sign)) == [1, 0]
    # Repeating an article in a resample repeats its vote.
    assert list(ca.majority(c, c.sign, np.array([0, 0, 1]))) == [-1, 0]


def test_unseen_uses_raw_records():
    rows = pd.DataFrame({"i": [0, 0, 1], "j": [1, 2, 2]})
    tied = pd.DataFrame({"i": [10, 10], "j": [20, 20], "sign": [1, -1]})
    assert list(ca.unseen(rows, tied, np.array([10, 20, 30])).index) == [1, 2]


def test_permutations_keep_camp_sizes_within_strata(monkeypatch):
    monkeypatch.setattr(ca, "PERMUTATIONS", 50)
    z = np.array([1, 1, -1, 0, 1, -1, -1, 0])
    strata = np.array([0, 0, 0, 0, 1, 1, 1, 0])
    draws = ca.permutations(np.random.default_rng(0), z, strata)
    assert (draws[0] == z).all() and (draws[:, z == 0] == 0).all()
    assert (draws[:, :3].sum(axis=1) == 1).all() and (draws[:, 4:7].sum(axis=1) == -1).all()


def synthetic(seed=0, n=60, private=True):
    """Two coalitions. With `private`, a third of each one sides with the other camp."""
    rng = np.random.default_rng(seed)
    party = np.arange(n) % 2
    camp = np.where(private & (np.arange(n) % 3 == 0), 1 - party, party)
    records = []
    titles = {"train": 6000, "pensions": 1500, "security": 1500}
    article = 0
    for year in (2014, 2018, 2022):
        for layer, size in titles.items():
            for _ in range(size):
                i, j = np.sort(rng.choice(n, 2, replace=False))
                sign = 1 if camp[i] == camp[j] else -1
                sign = -sign if rng.random() < 0.1 else sign
                records.append((f"a{article}", f"{year}H1", layer, year, i, j, sign))
                article += 1
    data = pd.DataFrame(
        records, columns=["article_id", "period", "layer", "year", "i", "j", "sign"]
    )
    label = [
        (a, f"{y}H1", "fechada", "P", f"c{party[a]}", f"p{party[a]}", party[a], 0)
        for a in range(n)
        for y in (2014, 2018, 2022)
    ]
    return data, table(label)


@pytest.mark.parametrize("private", [True, False])
def test_axis_wins_only_when_camps_differ_from_coalitions(monkeypatch, private):
    monkeypatch.setattr(ca, "PERMUTATIONS", 199)
    frame = ca.run(*synthetic(private=private), resamples=40, workers=2)
    main = frame[(frame["sample"] == "main") & frame.chosen & frame.contrast.str.startswith("C1")]
    within = frame[frame["sample"] == "within"]
    assert (main.available == main.pairs + main.no_axis).all()
    assert (within.rival == 0.5).all()
    if private:
        assert set(main.reading) == {"above_zero"} and set(within.reading) == {"transfer"}
    else:
        assert "above_zero" not in set(main.reading)
        assert "transfer" not in set(within.reading)

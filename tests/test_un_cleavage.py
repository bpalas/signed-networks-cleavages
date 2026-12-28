"""UN pilot guardrails using synthetic metadata and votes only."""

import numpy as np
import pandas as pd
import pytest

from scripts.studies.cleavage_pilot import evaluate
from scripts.studies.un_cleavage import AREAS, families, primary, summarize
from scripts.studies.un_controls import compare, equal_volume
from scripts.studies.un_reliability import reliability


def records():
    meta = pd.DataFrame(
        [
            (1, 1995, "co", "A title", "Title"),
            (2, 2000, "di", "A/55/251 1 - Agenda", "A TITLE : resolution / adopted"),
            (3, 2000, "di", "A/55/251 1 - Agenda", "Other title"),
            (4, 2000, "hr", "New description", None),
            (5, 2000, "hr", "The President: transcript", None),
            (6, 2001, "hr", "Other title", "Rephrasing"),
        ],
        columns=["event", "year", "topic", "descr", "short"],
    )
    return meta.assign(unres="R/" + meta.event.astype(str), date=meta.year.astype(str) + "-01-01")


def test_resolution_family_is_chronological_global_and_separate_from_vote_signs():
    data = records()
    m = families(data.iloc[::-1])
    assert list(m.loc[m.new, "event"]) == [1, 3, 4]
    assert list(m.loc[m.within, "event"]) == [1, 2, 3, 4]
    assert list(m.loc[m.strict, "event"]) == [1, 3]
    pd.testing.assert_frame_equal(m.iloc[:3], families(data.iloc[:3].assign(choice=-1)))
    with pytest.raises(ValueError, match="single resolution"):
        families(data.assign(unres="duplicate"))
    with pytest.raises(ValueError, match="metadata"):
        families(pd.concat([data, data.assign(topic="x")]))


def votes():
    rows = [
        (i, year, topic, f"{topic}-{year}-{j}", sign)
        for year in range(1990, 2020, 5)
        for topic in AREAS
        for j in range(1 if topic == "co" else 2)
        for i, sign in enumerate([1, 1, -1, -1])
    ]
    return pd.DataFrame(rows, columns=["actor", "year", "topic", "event", "choice"])


def test_destination_filter_never_removes_later_training_events():
    data = votes()
    window = [(1990, 1994, 1999, 2004)]
    full = evaluate(data, AREAS, window, seed=5, positions=3)
    held = evaluate(
        data,
        AREAS,
        window,
        seed=5,
        positions=3,
        diagnostics=True,
        test_events=data.loc[data.year.eq(2000) & data.topic.ne("co"), "event"],
    )
    for key in ("actors", "partition", "disagreement", "concentration", "memory"):
        pd.testing.assert_series_equal(held[key], full[key])
    assert held.coverage.eq(1).all() and held.small_share.eq(0.5).all()
    assert held[held["first"].eq("co")].a_status.eq("no divided cases").all()
    assert held.min_gain.count() == 10 and held.b_unique_table.all()
    assert not held.passes_null.any()


def test_no_fit_preserves_all_planned_comparisons():
    data = votes().assign(choice=1)
    meta = data[["event"]].drop_duplicates().assign(new=True)
    pairs = primary(data, meta, seed=5, positions=3)
    assert len(pairs) == 60
    assert summarize(pairs).predictive.eq(0).all()
    assert reliability(pairs).test_pairs.eq(0).all()


def test_equal_volume_selects_whole_decisions_in_each_period():
    train = votes()
    train = train[train.year <= 1995]
    selected = equal_volume(train, 1994, np.random.default_rng(17))
    assert selected.groupby(["year", "topic"]).event.nunique().eq(1).all()
    assert selected.groupby("event").size().eq(4).all()
    altered = equal_volume(train.assign(choice=0), 1994, np.random.default_rng(17))
    pd.testing.assert_series_equal(selected.event, altered.event)


def test_sensitivity_summary_weights_pairs_not_successful_fits():
    table = pd.DataFrame(
        {
            "first": ["a"] * 4,
            "second": ["b", "b", "c", "c"],
            "origin": 1999,
            "mode": "omit",
            "primary": [0.1, 0.1, -0.3, -0.3],
            "gain": [0.2, 0.4, np.nan, -0.1],
        }
    )
    row = compare(table).iloc[0]
    assert (row.scored, row.pairs, row.positive, row.common) == (3, 2, 1, 2)
    assert row.primary_on_common == pytest.approx(-0.1)
    assert row.variant_on_common == pytest.approx(0.1)

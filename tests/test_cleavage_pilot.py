"""Known signals and leakage controls. No network or external votes required."""

import numpy as np
import pandas as pd
import pytest
from signed_roles.geometry import Unidentified, geometry, overlap, transfer, unit_rows

from scripts.studies.cleavage_pilot import evaluate, fit, score, validate

A = [1, 1, -1, -1]
B = [1, -1, 1, -1]


def test_orthogonal_layers_and_rotation():
    one = geometry([A, A])
    other = geometry([B, B])
    assert one.concentration == pytest.approx(1)
    assert one.dimension == pytest.approx(1)
    assert overlap(one, other) == pytest.approx(0)
    assert overlap(one, geometry([-np.array(A), A])) == pytest.approx(1)
    assert transfer(one, [A, B]) == pytest.approx(0.5)
    with pytest.raises(Unidentified, match="tied"):
        geometry([A, B])
    with pytest.raises(Unidentified, match="constant"):
        geometry([A, [1] * 4])
    with pytest.raises(ValueError):
        geometry([[np.nan, 1, 2]])


def test_retrospective_bounds_and_invariants():
    rng = np.random.default_rng(13)
    for _ in range(20):
        train, target = rng.normal(size=(2, 5, 23))
        origin, future = geometry(train), geometry(target)
        u = unit_rows(target)
        q = u.T @ u / len(u)
        assert future.dimension == pytest.approx(1 / np.trace(q @ q))
        cross = (u @ u.T) ** 2
        off_diagonal = cross[~np.eye(len(u), dtype=bool)]
        assert 1 / future.dimension == pytest.approx(
            (1 + (len(u) - 1) * off_diagonal.mean()) / len(u)
        )
        assert future.concentration == pytest.approx(np.linalg.eigvalsh(q)[-1])
        assert overlap(future, geometry(-target[::-1] + 1.5)) == pytest.approx(1)
        m = overlap(origin, future)
        limit = future.concentration * m
        residual = (future.concentration - future.gap) * (1 - m)
        observed = transfer(origin, target)
        assert limit - 1e-12 <= observed <= limit + residual + 1e-12


def example():
    rows = [
        (actor, f"{year}-{topic}", year, topic, vote)
        for topic in "abcd"
        for year in [1, 2, 3]
        for actor, vote in enumerate(A)
    ]
    return pd.DataFrame(rows, columns=["actor", "event", "year", "topic", "choice"])


def trials(data):
    return evaluate(data, tuple("abcd"), [(1, 1, 2, 3)], seed=3, positions=20)


def test_identical_histories_opposite_transfer_and_no_new_actor_leakage():
    data = example()
    common = trials(data).iloc[0]
    assert (common["first"], common["second"]) == ("a", "b")
    assert common.a_ba == common.b_ba == pytest.approx(1)
    # Change the test, the hidden past and the set of future participants.
    data.loc[(data.year == 3) & (data.topic == "b"), "choice"] = B
    data.loc[(data.year < 3) & data.topic.isin(["a", "b"]), "choice"] = np.nan
    data.loc[len(data)] = [4, "3-b", 3, "b", 1]
    changed = trials(data).iloc[0]
    for col in ("actors", "dimension", "concentration", "gap", "memory", "disagreement", "a_ba"):
        assert common[col] == pytest.approx(changed[col])
    assert changed.b_ba == pytest.approx(0.25)
    # Only one item per destination, so no nontrivial rearrangement exists.
    assert changed.b_status == "immobile null"
    assert changed.p == changed.holm == 1
    assert not changed.passes_null


def test_guardrails_for_unit_topic_and_time():
    data = example()
    validate(data)
    with pytest.raises(ValueError, match="Duplicate"):
        validate(pd.concat([data, data]))
    for col, value in [("topic", "x"), ("year", 5)]:
        crossed = data.copy()
        crossed.loc[0, col] = value
        with pytest.raises(ValueError, match="shared"):
            validate(crossed)
    for bad in [data[data.year <= 2], data[data.topic.isin(["a", "b"])]]:
        with pytest.raises(ValueError, match="future"):
            fit(bad, ["a", "b"], 1, 2, 5)


def test_fail_closed_with_missing_support():
    data = example()
    fitted = fit(data[(data.year <= 2) & data.topic.isin(["c", "d"])], ["c", "d"], 1, 2, 7)
    for target in [data.iloc[:0], data.iloc[:4].assign(choice=1)]:
        result = score(fitted, target, 12, 10)
        assert result["evaluated"] == 0 and result["p"] == 1
    bad = trials(data[data.actor < 2])
    assert len(bad) == 6
    assert (bad.p == 1).all() and not bad.passes_null.any()


def test_valid_path_and_joint_correction():
    data = example()
    # Add one reversed vote per topic so that the margins can move.
    reverse = data.assign(event=data.event + "x", choice=-data.choice)
    frame = trials(pd.concat([data, reverse]))
    assert frame.status.eq("ok").all()
    assert frame.partition.nunique() == 1
    assert (frame.p == frame[["a_p", "b_p"]].max(axis=1)).all()
    assert (frame.holm >= frame.p).all()
    assert np.allclose(frame.min_excess, frame[["a_excess", "b_excess"]].min(axis=1))


def test_summary_preserves_failed_attempts_and_ignores_numeric_ties():
    from scripts.studies.cleavage_pilot import summarize

    bad = list(summarize(trials(example())))
    assert bad == [{"origin": 2, "pairs": 6, "both_vs_null": 0, "measured": 0}]
    data = example()
    frame = trials(pd.concat([data, data.assign(event=data.event + "x", choice=-data.choice)]))
    frame["min_gain"] = 1e-16
    assert next(summarize(frame))["both_vs_rate"] == 0


def test_fixed_rate_split_is_independent_of_learned_camp_sizes():
    data = example()
    history = data[data.year <= 2].copy()
    history["choice"] = np.tile([1, 1, 1, -1], len(history) // 4)
    model = fit(history, list("abcd"), 1, 2, 13, median_rates=True)
    assert abs(model.predictions[0].sum()) == 2
    rules = model.predictions[2:]
    assert (rules.sum(axis=1) == 0).all()
    assert (rules[:, -1] == -1).all()

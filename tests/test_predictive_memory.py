from itertools import combinations, product

import numpy as np
import pandas as pd
import pytest
from signed_roles.memory import (
    add_labels,
    calibrate,
    extend,
    features,
    new_pairs,
    paired_gain,
)

from scripts.chamber_reference import index_members, tokens
from scripts.memory_audit import OUT, graph
from scripts.predictive_memory import affiliations, article_pairs, consolidate, make_samples


def test_history_includes_reverse_ties_and_intermediaries_outside_the_panel():
    past = pd.DataFrame({"i": [1, 5, 5, 3], "j": [0, 1, 2, 4], "net": [0, -1, 0, 1]})
    target = pd.DataFrame({"i": [0, 1, 0], "j": [1, 2, 4], "sign": [1, 1, -1]})
    new = new_pairs(past, target, 6)
    assert new.j.tolist() == [2, 4]
    assert new.remote.tolist() == [False, True]
    assert new_pairs(past, target.iloc[:0], 6).empty


def test_one_synchronous_step_ties_and_global_inversion():
    g = graph(
        pd.DataFrame({"i": [0, 1, 0, 3, 1], "j": [2, 2, 3, 4, 5], "sign": [1, 1, -1, 1, 1]}), 6
    )
    seed = pd.DataFrame({"z": [1, -1]})
    panel = extend(seed, g)
    assert panel.z.to_dict() == {0: 1, 1: -1, 3: -1, 5: -1}
    pairs = pd.DataFrame({"i": [3, 0], "j": [5, 5]})
    a = features(pairs, panel, g)
    b = features(pairs, extend(-seed, g), g)
    pd.testing.assert_frame_equal(a, b)
    assert a.axis.tolist() == [1, -1]
    assert features(pairs.iloc[:0], panel, g).empty


def test_three_edge_path_is_available_even_without_common_neighbor():
    g = graph(pd.DataFrame({"i": [0, 1, 2], "j": [1, 2, 3], "sign": [1, -1, 1]}), 4)
    sample = features(
        pd.DataFrame({"i": [0, 3], "j": [3, 0]}), pd.DataFrame({"z": [1, -1]}, index=[0, 3]), g
    )
    assert not sample[["concordant", "discordant"]].to_numpy().any()
    np.testing.assert_allclose(sample.path3, np.arcsinh(-1))


def test_held_signs_and_future_cannot_modify_forecasts():
    records = [
        (2014, "other", i, j, (-1) ** (i + j))
        for i, j in combinations(range(7), 2)
        if (i, j) not in [(0, 1), (2, 3), (4, 5)]
    ]
    records.extend(
        [
            (2016, "other", 0, 1, -1),
            (2016, "other", 2, 3, 1),
            (2016, "seguridad", 0, 2, 1),
            (2018, "pension_afp", 4, 5, 1),
        ]
    )
    df = pd.DataFrame(records, columns=["year", "macro_topic", "i", "j", "net"])
    changed = df.copy()
    changed.loc[changed.macro_topic != "other", "net"] *= -1
    for a, b in zip(make_samples(df, 7, 2014), make_samples(changed, 7, 2014), strict=True):
        pd.testing.assert_frame_equal(a[1], b[1])
        x, y = (v[2]["pension_afp"][1] for v in (a, b))
        assert len(x) == 1 and x.sign.iloc[0] == -y.sign.iloc[0]
        pd.testing.assert_frame_equal(x.drop(columns="sign"), y.drop(columns="sign"))


def test_nested_brier_gain_is_paired_and_constant_columns_are_safe():
    sample = pd.DataFrame(
        {
            "i": [0, 0, 1, 1],
            "j": [2, 3, 2, 3],
            "sign": [1, -1, -1, 1],
            "x": [1] * 4,
            "axis": [1, -1, -1, 1],
        }
    )
    base = calibrate(sample, ["x"]).probability(sample)
    aug = calibrate(sample, ["x", "axis"]).probability(sample)
    stats = paired_gain(sample, base, aug, 123, 100)
    assert stats["brier_base"] == pytest.approx(0.25)
    assert stats["low"] > 0
    assert paired_gain(sample, aug, base, 123, 100)["gain"] == pytest.approx(-stats["gain"])
    with pytest.raises(ValueError):
        calibrate(sample.iloc[:1], ["x"])


def test_article_votes_use_first_copy_only_and_keep_raw_history():
    articles = pd.DataFrame(
        {
            "article_id": [2, 1, 3],
            "period": ["2018H1", "2014H1", "2015H1"],
            "title": ["AFP", "other", "AFP"],
            "date": ["2018", "2014", "2015"],
            "body": ["digest", "digest", ""],
        }
    )
    records = pd.DataFrame(
        {
            "article_id": [1, 1, 2, 3],
            "period": ["2014H1"] * 2 + ["2018H1", "2015H1"],
            "from_type": ["roster_actor"] * 4,
            "to_type": ["roster_actor"] * 4,
            "from_aid": [20, 10, 30, 20],
            "to_aid": [10, 20, 10, 30],
            "sign": [1, -1, 1, 0],
        }
    )
    data, _ = article_pairs(articles, records)
    assert len(data) == 3 and data.iloc[0].net == 0
    assert data.macro_topic.tolist() == ["train", "exclude", "exclude"]


def test_dated_labels_ignore_unknowns_and_other_cutoffs(tmp_path):
    path = tmp_path / "labels.csv"
    frame = pd.DataFrame(
        {
            "name": ["x", "y", "z", "x"],
            "day": ["2015-10-01"] * 3 + ["2017-10-01"],
            "evidence": ["fechada", "extendida", "fechada", "fechada"],
            "party": ["A", "A", "IND", "B"],
            "pact": ["", "", "", ""],
            "coalition": ["A", "A", "", "B"],
            "coalition_in_government": [0, 0, 0, 1],
            "source_start": ["2015-01-01"] * 4,
            "source_end": ["2017-12-31"] * 4,
        }
    )
    frame.to_csv(path, index=False)
    actors = pd.Series({"x": 0, "y": 1, "z": 2})
    test = pd.DataFrame({"i": [0, 1], "j": [1, 2]})
    _, labels = affiliations(path, actors, "name", test)
    assert labels[2015].party.to_dict() == {0: "A"} and labels[2017].party.to_dict() == {0: "B"}
    assert add_labels(test, labels[2015]).empty
    frame.loc[0, "source_start"] = "2016-01-01"
    frame.to_csv(path, index=False)
    with pytest.raises(ValueError, match="interval"):
        affiliations(path, actors, "name", test)


def test_aliases_collapse_before_novelty_and_ambiguity_is_visible():
    person = {"Nombre": "Ana", "Nombre2": "", "ApellidoPaterno": "Sol", "ApellidoMaterno": "Díaz"}
    lookup = index_members([dict(person, Id=1), dict(person, Id=2, ApellidoMaterno="Luz")])
    assert lookup[tokens("ana sol")] == {1, 2} and lookup[tokens("ana sol diaz")] == {1}
    raw = pd.DataFrame({"i": [0, 1, 2], "j": [2, 2, 3]})
    table = pd.DataFrame({"id": [0, 2], "member_id": [9, 9], "name": ["a", "alias"]})
    merged, _ = consolidate(raw, table)
    assert merged.values.tolist() == [[0, 1], [0, 3]]


def test_path_formula_by_exact_enumeration():
    # Symmetric latent actor signs. Observe a noisy path of length three and
    # a future edge with independent endpoint drift and layer noise.
    eta, beta, q, rho, h = 0.6, 0.7, 0.8, 0.9, 2
    means = [0] * 4 + [eta] * 3 + [rho**h] * 2 + [q] * 2 + [beta]
    joint = np.zeros((2, 2))
    for state in product((-1, 1), repeat=len(means)):
        a, b, c, d, e, f, g, u, v, k, l, w = state
        path = (a * b * e) * (b * c * f) * (c * d * g)
        future = a * d * u * v * k * l * w
        mass = np.prod([(1 + x * m) / 2 for x, m in zip(state, means, strict=True)])
        joint[int(path > 0), int(future > 0)] += mass
    signal = beta * q**2 * rho ** (2 * h) * eta**3
    assert np.trace(joint) == pytest.approx((1 + signal) / 2)
    cond = joint[:, 1] / joint.sum(axis=1)
    assert np.sum(joint.sum(axis=1) * (cond - 0.5) ** 2) == pytest.approx(signal**2 / 4)


def test_published_cells_retain_insufficient_support():
    data = pd.read_csv(OUT.parent / "predictive-memory.csv")
    remote = data.query("support == 'remote'")
    assert len(remote) == 32 and remote.screen.eq("insufficient").all()
    assert remote[remote.control == "dated"].pairs.sum() == 0
    local = remote[remote.control == "local"]
    assert local.groupby("model").pairs.sum().to_dict() == {"core": 67, "extended": 699}
    assert (local.pairs <= local.known).all()
    assert (local.low < 0).all() and (local.high > 0).all()


def test_balance_identity_and_switch_cut():
    # Unequal sign frequencies, sparse support, and one actor changing camps.
    from scripts.memory_audit import ba

    i, j = np.array([[0, 1, 1, 2, 2], [1, 2, 3, 3, 4]])
    y = np.array([1, 1, 1, -1, 1])
    a, b = np.array([1, 1, -1, 1, -1]), np.array([1, 1, 1, 1, -1])
    old, new = a[i] * a[j], b[i] * b[j]
    pos, share = (y > 0).mean(), (old > 0).mean()
    chance = pos * share + (1 - pos) * (1 - share)
    assert (old == y).mean() - chance == pytest.approx(4 * pos * (1 - pos) * (ba(old, y) - 0.5))
    changed = a != b
    cut = changed[i] ^ changed[j]
    np.testing.assert_array_equal(cut, old != new)
    weights = np.where(y > 0, 0.5 / (y > 0).sum(), 0.5 / (y < 0).sum())
    assert ba(new, y) - ba(old, y) == pytest.approx(
        weights[cut].sum() - 2 * weights[cut & (new != y)].sum()
    )


def test_historical_snapshot_ignores_future_identity(tmp_path):
    path = tmp_path / "members.csv"
    pd.DataFrame(
        {
            "name": ["a", "b"],
            "member_id": [1, 1],
            "day": ["2017-10-01"] * 2,
            "evidence": ["fechada"] * 2,
            "party": ["A"] * 2,
            "pact": [""] * 2,
            "coalition": ["A"] * 2,
            "coalition_in_government": [0, 0],
            "source_start": ["2017-01-01"] * 2,
            "source_end": ["2018-03-10"] * 2,
        }
    ).to_csv(path, index=False)
    raw = pd.DataFrame({"i": [0], "j": [1]})
    networks, _ = affiliations(path, pd.Series({"a": 0, "b": 1}), "name", raw)
    assert len(networks[2015]) == 1 and networks[2017].empty

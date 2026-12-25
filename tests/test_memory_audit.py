"""Public Chile pilot. Synthetic tests do not depend on the sibling repository."""

import numpy as np
import pandas as pd
import pytest

from scripts.memory_audit import (
    OUT,
    THESIS,
    TWO,
    WINDOWS,
    ba,
    candidates,
    fit,
    graph,
    load,
    predict,
    training,
)
from scripts.memory_audit.margins import conditional, exact, movable
from scripts.memory_audit.resampling import draws, reweight


def test_time_topic_and_history_exclusions():
    df = pd.DataFrame(
        [
            (2014, "salud", 1, 2, 2),
            (2015, "seguridad", 1, 3, 1),
            (2017, "pension_afp", 1, 4, 0),
            (2021, "otro", 1, 5, -1),
            *((2022, "seguridad", 1, k, 1) for k in range(2, 8)),
            (2023, "seguridad", 1, 7, -1),
            (2026, "seguridad", 1, 8, 1),
        ],
        columns=["year", "macro_topic", "i", "j", "net"],
    )
    assert training(df, 2014).values.tolist() == [[1, 2, 1]]
    new, total = candidates(df, 2022, "seguridad")
    assert total == 5
    assert new.values.tolist() == [[1, 6, 1]]


def test_neighbors_include_actors_outside_the_panel_and_canceling_paths():
    train = pd.DataFrame({"i": [0, 0, 1, 1], "j": [3, 4, 3, 4], "sign": [1, -1, 1, 1]})
    panel = pd.DataFrame({"z": [1, 1, -1], "tendency": [0, 0, -0.2], "strata": [0, 0, 1]})
    future = pd.DataFrame({"i": [0, 0, 1], "j": [1, 2, 3], "sign": [1, -1, 1]})
    cells = predict(future, panel, graph(train, 5))
    assert cells.common.tolist() == [True, False]
    assert cells.triad.tolist() == [0, 0]
    assert ba(cells.triad.to_numpy(), cells.sign.to_numpy()) == 0.5
    assert np.isnan(ba(np.ones(3), np.ones(3)))
    panel["strata"] = [0, 1, 0]
    perm = draws(panel, 1, 12)
    assert (perm[:, 1] == 1).all() and (perm[:, 0] + perm[:, 2] == 0).all()


def test_composition_weights_shared_across_cells():
    df = pd.DataFrame(
        {
            "i": [0, 0, 1],
            "j": [1, 2, 2],
            "sign": [1, 1, -1],
            "axis": [1, -1, -1],
            "rate": [-1, 1, 1],
            "triad": [0, 0, 0],
        }
    )
    result = reweight([df, df.copy()], 137, 20)
    np.testing.assert_allclose(result[0, 0], [0.75, 0.25, 0.5])
    np.testing.assert_array_equal(result[:, 0], result[:, 1])
    assert result[:, 0, 0].std() > 0
    with pytest.raises(ValueError, match="Both signs"):
        reweight([df.iloc[:2]], 3, 20)


def test_mobility_and_exact_tail_ignore_frozen_leaf():
    i, j = np.array([0, 1, 2, 0, 3]), np.array([1, 2, 3, 3, 4])
    y = np.array([1, -1, 1, -1, 1])
    mask = movable(i, j, y)
    assert mask.tolist() == [True, True, True, True, False]
    assert exact(i, j, y, y, mask) == {"configurations": 2, "exact_p": 0.5}
    assert exact(i, j, y, -y, mask)["exact_p"] == 1
    test = conditional(i, j, y, y, seed=51, sweeps=1, positions=100)
    assert (test["cycles"], test["moved"], test["levels"]) == (1, 4, 2)
    assert test["p"] == 0.5


def test_a_six_cycle_can_move_even_when_the_square_chain_cannot():
    i, j = np.array([0, 1, 2, 3, 4, 0]), np.array([1, 2, 3, 4, 5, 5])
    y = np.array([1, -1] * 3)
    assert movable(i, j, y).all()
    assert conditional(i, j, y, y, 1, 1)["p"] == 1


def test_aggregate_consistency():
    chile = pd.read_csv(OUT / "chile.csv")
    neighbors = pd.read_csv(OUT / "vecinos.csv")
    summary = pd.read_csv(OUT / "conjunto.csv")
    assert len(chile) == 6
    assert neighbors.groupby("group").pairs.sum().to_dict() == {"common": 1900, "no_common": 118}
    adjacent = chile[chile.end - chile.start == 4]
    assert adjacent.pairs.sum() == neighbors.pairs.sum()
    avg = summary[summary.selection == "adjacent"].set_index("measure").value
    for method in ["axis", "rate", "triad"]:
        assert avg[method] == pytest.approx(adjacent[method].mean(), abs=1e-6)
    assert avg["gap_rate"] == pytest.approx(0.097123)
    mobility = pd.read_csv(OUT / "movilidad.csv")
    assert mobility.can_flip.tolist() == [659, 4, 215, 163, 99, 20]
    controls = pd.read_csv(OUT / "controles.csv")
    assert controls[controls.holm6 <= 0.05].groupby("sweeps").size().to_dict() == {2: 1, 4: 1}


@pytest.mark.skipif(
    not (THESIS / "data/mart/signed_network.parquet").exists(), reason="No public thesis"
)
def test_six_public_cells_from_source():
    df, labels = load()
    actual = []
    for start, end in WINDOWS:
        panel, g = fit(training(df, start), len(labels))
        for topic in TWO:
            new, _ = candidates(df, end, topic)
            test = predict(new, panel, g)
            actual.append(
                [len(test), ba(test["axis"].to_numpy(), test.sign.to_numpy()), test.common.sum()]
            )
    expected = [
        [889, 0.600733, 836],
        [188, 0.648407, 178],
        [523, 0.609568, 498],
        [418, 0.599607, 388],
    ]
    np.testing.assert_allclose(actual[:4], expected, atol=5e-7)
    np.testing.assert_allclose(
        np.array(actual)[4:, :2], [[232, 0.662845], [133, 0.545819]], atol=5e-7
    )

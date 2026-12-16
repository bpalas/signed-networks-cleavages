import numpy as np
import pandas as pd
import pytest
from signed_roles.annotations import read_companion, write_groups, write_topics
from signed_roles.builders.extra import travian_period
from signed_roles.df4 import benjamini_hochberg, clause_table, level, verdicts
from signed_roles.network import NetworkError, SignedNetwork


def test_benjamini_hochberg_matches_reference():
    q = benjamini_hochberg(pd.Series([0.01, 0.04, 0.03, np.nan, 0.5]))
    assert np.allclose(q.iloc[[0, 1, 2, 4]], [0.04, 0.0533333, 0.0533333, 0.5])
    assert np.isnan(q.iloc[3])


def rows(network, clause, statistic, ps):
    return [(network, clause, str(i), statistic, 0.0, 0.0, 0.0, p, "x", 100, 10) for i, p in enumerate(ps)]


COLUMNS = ["network_id", "clause", "unit", "statistic", "obs", "null_mean", "null_sd", "p", "null", "reps", "n"]


def test_verdicts_follow_the_thesis_ladder():
    data = pd.DataFrame(
        rows("a", "cl1", "pol_e", [0.001] * 4)
        + rows("a", "cl3", "r", [0.001] * 3) + rows("a", "cl3", "agreement", [0.001, 0.001, 0.9])
        + rows("a", "cl4", "concordance", [0.001] * 4)
        + rows("b", "cl1", "pol_e", [0.001, 0.9, 0.9])
        + rows("b", "cl4", "concordance", [0.001] * 3),
        columns=COLUMNS,
    )
    table = clause_table(data).set_index(["network_id", "clause"])
    assert table.loc[("a", "cl3"), "share"] == pytest.approx(2 / 3)
    assert table.loc[("a", "cl2"), "verdict"] == "n/e"
    out = verdicts(data).set_index("network_id")
    assert out.loc["a", "level"] == "clivaje debil" and out.loc["a", "ceiling"] == "clivaje debil"
    assert out.loc["a", "beyond_ladder"] == "cl4"
    assert out.loc["b", "level"] == "sin polarizacion" and out.loc["b", "ceiling"] == "polarizacion estructural"


def test_level_stops_at_first_failure_and_ceiling_at_first_gap():
    assert level({"cl1": "si", "cl2": "si", "cl3": "si", "cl4": "si"}) == ("clivaje anclado", "clivaje anclado")
    assert level({"cl1": "si", "cl2": "si", "cl3": "no", "cl4": "si"}) == ("polarizacion estructural", "clivaje anclado")
    assert level({"cl1": "si", "cl2": "n/e", "cl3": "si", "cl4": "si"}) == ("clivaje debil", "clivaje debil")


def network(tmp_path):
    edges = pd.DataFrame({"u": [0, 1], "v": [1, 2], "sign": [1, -1]})
    meta = {"network_id": "toy", "domain": "test", "source": "test", "builder": "test"}
    return SignedNetwork.from_edges(edges, ["a", "b", "c"], meta).write(tmp_path)


def test_companions_round_trip_and_validation(tmp_path):
    path = network(tmp_path)
    write_groups(path, pd.DataFrame({"node": [0, 1], "t": [-1, -1], "group": ["x", "y"]}))
    write_topics(path, pd.DataFrame({"u": [0], "v": [1], "t": [0], "sign": [1], "weight": [2.0], "topic": ["k"]}))
    assert read_companion(path, "groups")["group"].tolist() == ["x", "y"]
    assert read_companion(path, "topics")["weight"].tolist() == [2.0]
    with pytest.raises(NetworkError):
        write_groups(path, pd.DataFrame({"node": [5], "t": [-1], "group": ["x"]}))
    with pytest.raises(NetworkError):
        write_topics(path, pd.DataFrame({"u": [1], "v": [0], "t": [0], "sign": [1], "weight": [1.0], "topic": ["k"]}))


def test_ocean_basins_of_known_cells():
    from signed_roles.builders.annotations import grid_basins, ocean_basin
    assert ocean_basin(0, 200) == "pacific" and ocean_basin(0, 330) == "atlantic"
    assert ocean_basin(-20, 80) == "indian" and ocean_basin(20, 275) == "atlantic"
    assert ocean_basin(40, 15) == "atlantic" and ocean_basin(-10, 275) == "pacific"
    assert grid_basins(["+0_200", "-20_80"])["group"].tolist() == ["pacific", "indian"]


def test_travian_period_caps_the_last_window():
    days = pd.Series([1, 7, 8, 21, 22, 30])
    assert travian_period(days, 7).tolist() == [0, 0, 1, 2, 3, 3]
    assert travian_period(days, None).tolist() == [0] * 6
    assert travian_period(30, 7) == 3

import numpy as np
import pandas as pd

from signed_roles.builders.synthetic import PlantedRolesConfig, generate, p_norm


def test_reproducible_with_seed():
    a, _ = generate(PlantedRolesConfig("a", n_nodes=300, seed=7))
    b, _ = generate(PlantedRolesConfig("b", n_nodes=300, seed=7))
    pd.testing.assert_frame_equal(a.edges, b.edges)


def test_size_and_mean_degree():
    net, truth = generate(PlantedRolesConfig("s", n_nodes=2000, mean_degree=10, seed=1))
    assert net.n_nodes == 2000
    assert len(net.edges) == 10_000
    assert set(truth["role"]) == {"organizer", "disputed", "loyal_periphery", "marginal"}


def test_planted_roles_are_recoverable_in_degree_purity_plane():
    net, truth = generate(PlantedRolesConfig("r", n_nodes=3000, mean_degree=14, seed=3))
    block = truth.sort_values("node")["block"].to_numpy()
    scores = p_norm(net.edges, block).merge(truth[["node", "role"]], on="node").dropna()
    by_role = scores.groupby("role")[["degree", "p_norm"]].median()
    assert by_role.loc["organizer", "degree"] > 3 * by_role.loc["loyal_periphery", "degree"]
    assert by_role.loc["disputed", "degree"] > 3 * by_role.loc["marginal", "degree"]
    assert by_role.loc["organizer", "p_norm"] > by_role.loc["disputed", "p_norm"] + 0.2
    assert by_role.loc["loyal_periphery", "p_norm"] > by_role.loc["marginal", "p_norm"] + 0.2


def test_temporal_flips_change_blocks_over_time():
    cfg = PlantedRolesConfig("t", n_nodes=1000, n_periods=5, block_flip_prob=0.1, seed=4)
    net, truth = generate(cfg)
    assert sorted(net.edges["t"].unique()) == [0, 1, 2, 3, 4]
    first = truth[truth["t"] == 0].set_index("node")["block"]
    last = truth[truth["t"] == 4].set_index("node")["block"]
    changed = ((first != last) & (first != 0)).mean()
    assert 0.1 < changed < 0.6


def test_neutral_nodes_have_no_purity():
    net, truth = generate(PlantedRolesConfig("n", n_nodes=500, neutral_fraction=0.2, seed=5))
    block = truth.sort_values("node")["block"].to_numpy()
    scores = p_norm(net.edges, block)
    assert np.isnan(scores.loc[block == 0, "p_norm"]).all()

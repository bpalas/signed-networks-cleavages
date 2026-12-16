import numpy as np

from signed_roles.builders.extra import remove_global_mode, top_edges, travian_network
from signed_roles.builders.finance import CorrelationNetworkConfig, allowed_pairs


def test_allowed_pairs_drops_nearby_cells():
    labels = ["+0_0", "+0_10", "+0_40", "+60_0"]
    mask = allowed_pairs(labels, CorrelationNetworkConfig("x", min_distance_km=2000))
    assert mask.tolist()[:3] == [False, True, True]
    assert allowed_pairs(labels, CorrelationNetworkConfig("x")) is None


def test_travian_sign_is_net_cooperation(tmp_path):
    for folder in ("Attacks-Network-CSV", "Messages-Network-CSV", "Trades-Network-CSV"):
        (tmp_path / folder).mkdir()
    (tmp_path / "Attacks-Network-CSV" / "attacks-timestamped-2009-12-1.csv").write_text("1,1,2\n2,1,2\n3,3,4\n")
    (tmp_path / "Messages-Network-CSV" / "messages-timestamped-2009-12-1.csv").write_text("1,2,1\n2,3,4\n")
    (tmp_path / "Trades-Network-CSV" / "trades-timestamped-2009-12-1.csv").write_text("1,5,6\n")
    net = travian_network(tmp_path, None, "toy")
    signs = {tuple(sorted((net.labels[u], net.labels[v]))): s for u, v, s in net.edges[["u", "v", "sign"]].values}
    assert signs == {("1", "2"): -1, ("5", "6"): 1}


def test_global_mode_removal_creates_negatives_from_positive_blocks():
    corr = np.full((6, 6), 0.3)
    corr[:3, :3] = corr[3:, 3:] = 0.7
    np.fill_diagonal(corr, 1.0)
    residual = remove_global_mode(corr)
    assert (corr > 0).all()
    assert residual[0, 4] < 0 and residual[0, 1] > 0
    assert np.allclose(np.diag(residual), 1.0)


def test_top_edges_keeps_strongest_pairs():
    corr = np.eye(4)
    corr[0, 1] = corr[1, 0] = -0.9
    corr[2, 3] = corr[3, 2] = 0.5
    edges = top_edges(corr, density=2 / 6)
    assert list(zip(edges["u"], edges["v"], edges["sign"])) == [(0, 1, -1), (2, 3, 1)]

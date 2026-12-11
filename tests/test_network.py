import pandas as pd
import pytest

from signed_roles.network import NetworkError, SignedNetwork

META = {"network_id": "toy", "domain": "test", "source": "test", "builder": "test"}


def toy_edges() -> pd.DataFrame:
    return pd.DataFrame({"u": [1, 0, 2], "v": [0, 2, 1], "sign": [1, -1, -1]})


def test_from_edges_orders_pairs_and_fills_defaults():
    net = SignedNetwork.from_edges(toy_edges(), ["a", "b", "c"], META)
    assert (net.edges["u"] < net.edges["v"]).all()
    assert (net.edges["weight"] == 1.0).all()
    assert (net.edges["t"] == 0).all()


def test_roundtrip(tmp_path):
    net = SignedNetwork.from_edges(toy_edges(), ["a", "b", "c"], META)
    path = net.write(tmp_path)
    back = SignedNetwork.read(path)
    pd.testing.assert_frame_equal(back.edges, net.edges)
    assert back.labels == ["a", "b", "c"]
    assert back.meta == META


@pytest.mark.parametrize(
    "edges, error",
    [
        (pd.DataFrame({"u": [0], "v": [0], "sign": [1]}), "self-loop"),
        (pd.DataFrame({"u": [0], "v": [5], "sign": [1]}), "out of range"),
        (pd.DataFrame({"u": [0], "v": [1], "sign": [0]}), "sign"),
        (pd.DataFrame({"u": [0, 1], "v": [1, 0], "sign": [1, -1]}), "duplicate"),
    ],
)
def test_rejects_invalid_edges(edges, error):
    with pytest.raises(NetworkError, match=error):
        SignedNetwork.from_edges(edges, ["a", "b", "c"], META)


def test_rejects_missing_metadata():
    with pytest.raises(NetworkError, match="metadata"):
        SignedNetwork.from_edges(toy_edges(), ["a", "b", "c"], {"network_id": "toy"})

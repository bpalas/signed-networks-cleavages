import gzip

import pandas as pd

from signed_roles.builders.public import collapse_directed, largest_component, read_snap_rfa


def test_collapse_sums_directions_and_drops_cancelling_pairs():
    records = pd.DataFrame({
        "src": ["a", "b", "a", "c", "a", "d"],
        "dst": ["b", "a", "c", "a", "a", "a"],
        "value": [5, 2, 1, -1, 3, -4],
        "year": [0, 0, 0, 0, 0, 0],
    })
    edges, labels, _ = collapse_directed(records, by_period=False)
    assert labels == ["a", "b", "c", "d"]
    pairs = {(labels[u], labels[v]): (s, w) for u, v, s, w in edges[["u", "v", "sign", "weight"]].itertuples(index=False)}
    assert pairs == {("a", "b"): (1, 2.0), ("a", "d"): (-1, 1.0)}


def test_collapse_by_year_keeps_periods_apart():
    records = pd.DataFrame({"src": ["a", "a"], "dst": ["b", "b"], "value": [1, -1], "year": [2005, 2007]})
    edges, _, years = collapse_directed(records, by_period=True)
    assert years == [2005, 2007]
    assert sorted(zip(edges["t"], edges["sign"])) == [(0, 1), (1, -1)]


def test_read_snap_rfa_drops_neutral_and_parses_year(tmp_path):
    text = ("SRC:A\nTGT:B\nVOT:1\nRES:1\nYEA:2008\nDAT:x\nTXT:y\n\n"
            "SRC:C\nTGT:B\nVOT:0\nRES:1\nYEA:2008\nDAT:x\nTXT:y\n\n"
            "SRC:C\nTGT:A\nVOT:-1\nRES:-1\nYEA:2010\nDAT:x\nTXT:y\n")
    path = tmp_path / "rfa.txt.gz"
    with gzip.open(path, "wt") as f:
        f.write(text)
    records = read_snap_rfa(path)
    edges, labels, _ = collapse_directed(records, by_period=False)
    assert len(records) == 3
    assert len(edges) == 2


def test_negative_wins_makes_conflicting_pairs_negative():
    records = pd.DataFrame({
        "src": ["a", "b", "a", "c"],
        "dst": ["b", "a", "c", "a"],
        "value": [5, -1, 2, 3],
        "year": [0, 0, 0, 0],
    })
    edges, labels, _ = collapse_directed(records, by_period=False, rule="negative_wins")
    pairs = {(labels[u], labels[v]): s for u, v, s in edges[["u", "v", "sign"]].itertuples(index=False)}
    assert pairs == {("a", "b"): -1, ("a", "c"): 1}


def test_largest_component_drops_small_islands_and_relabels():
    edges = pd.DataFrame({"u": [0, 1, 3], "v": [1, 2, 4], "sign": [1, -1, 1], "weight": 1.0, "t": 0})
    kept, labels = largest_component(edges, ["a", "b", "c", "d", "e"])
    assert labels == ["a", "b", "c"]
    assert sorted(zip(kept["u"], kept["v"])) == [(0, 1), (1, 2)]

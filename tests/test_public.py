import gzip

import pandas as pd

from signed_roles.builders.public import (
    collapse_directed,
    largest_component,
    read_graphml,
    read_pajek_windows,
    read_snap_rfa,
)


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


def test_read_pajek_windows_assigns_years_and_labels(tmp_path):
    path = tmp_path / "cow.net"
    path.write_text(
        '*Vertices 3\n 1 "USA" 0.1 0.2 0.5\n 2 "USR" 0.3 0.4 0.5\n 3 "UK" 0.5 0.6 0.5\n'
        '*Edges :46 "46-49"\n 1 2 -1\n 1 3 1\n*Edges :47 "47-50"\n 2 3 -1\n',
        encoding="utf-8",
    )
    frame = read_pajek_windows(path)
    assert frame.values.tolist() == [["USA", "USR", -1.0, 1946], ["USA", "UK", 1.0, 1946], ["USR", "UK", -1.0, 1947]]


def test_read_graphml_reads_signs(tmp_path):
    path = tmp_path / "g.graphml"
    path.write_text(
        '<?xml version="1.0"?><graphml xmlns="http://graphml.graphdrawing.org/xmlns">'
        '<key attr.name="weight" attr.type="long" for="edge" id="d0"/><graph edgedefault="undirected">'
        '<node id="0"/><node id="1"/><node id="2"/>'
        '<edge source="0" target="1"><data key="d0">-1</data></edge>'
        '<edge source="1" target="2"><data key="d0">1</data></edge></graph></graphml>',
        encoding="utf-8",
    )
    frame = read_graphml(path)
    assert frame[["src", "dst", "value"]].values.tolist() == [["0", "1", -1.0], ["1", "2", 1.0]]

"""Independent checks on the frozen inputs for porting Cl1 to Rust."""

import csv
import json
from pathlib import Path
from statistics import mean, stdev

import pyarrow as pa
import pytest

GOLDEN = Path(__file__).parent / "rust_reference" / "golden"


def check_stats(edges, side, stats):
    assert set(side) <= {-1, 0, 1}
    internal, external = [], []
    for (u, v), sign in edges.items():
        if side[u] and side[v]:
            (internal if side[u] == side[v] else external).append(sign)
    m = len(internal) + len(external)
    assert stats == {
        "edges": m,
        "assigned": len(side) - side.count(0),
        "pol_e": (sum(internal) - sum(external)) / m,
        "cc_pos": internal.count(1) / len(internal),
        "cc_neg": external.count(-1) / len(external),
    }


def check_fixture(ref, rows):
    assert ref["active"] == [[i for i in range(n) if i != 3] for n in (11, 10)]
    for t, active in enumerate(ref["active"]):
        assert sorted({e[k] for e in rows if e["t"] == t for k in ("u", "v")}) == active
    assert [e["sign"] for e in rows if (e["u"], e["v"]) == (0, 1)] == [1, -1]
    local = {node: i for i, node in enumerate(ref["active"][0])}
    edges = {(local[e["u"]], local[e["v"]]): e["sign"] for e in rows if e["t"] == 0}
    assert len(edges) == 45
    check_stats(edges, ref["side"], ref["stats"])
    check_stats(edges, **ref["neutral"])
    assert ref["neutral"]["side"].count(0) == 1
    assert ref["stopping"] == {"budget": 51, "h": 10, "early": 50, "partial": 51}
    assert len(ref["trace"]) == 51
    # Julia's upper triangle is stored column first.
    pairs = sorted(edges, key=lambda pair: pair[::-1])
    for draw in ref["trace"]:
        perm = draw["permutation"]
        assert sorted(perm) == list(range(len(edges)))
        shuffled = {pair: edges[pairs[j]] for pair, j in zip(pairs, perm, strict=True)}
        check_stats(shuffled, draw["side"], draw["stats"])
    assert sum(d["stats"]["pol_e"] >= ref["stats"]["pol_e"] for d in ref["trace"][:50]) < 10


@pytest.fixture
def fixture_data():
    table = pa.ipc.open_file(str(GOLDEN / "cl1-small.edges.arrow")).read_all()
    assert table.schema.metadata[b"n_nodes"] == b"11"
    return json.loads((GOLDEN / "reference.json").read_text()), table.to_pylist()


def test_reference_and_cli(fixture_data):
    ref, rows = fixture_data
    check_fixture(ref, rows)
    with (GOLDEN / "cl1.csv").open() as f:
        results = list(csv.DictReader(f))
    assert len(results) == 4
    assert {r["statistic"] for r in results} == {"pol_e", "cc_pos", "cc_neg", "assigned_share"}
    for row in results:
        assert (row["clause"], row["unit"], row["n"], row["reps"]) == ("cl1", "0", "10", "51")
        key = row["statistic"]

        def value(stats, key=key):
            return stats["assigned"] / 10 if key == "assigned_share" else stats[key]

        obs = value(ref["stats"])
        draws = [value(d["stats"]) for d in ref["trace"]]
        p = (1 + sum(x >= obs for x in draws)) / (1 + len(draws))
        actual = [float(row[k]) for k in ("obs", "null_mean", "null_sd", "p")]
        assert actual == pytest.approx([obs, mean(draws), stdev(draws), p], abs=5e-6)


@pytest.mark.parametrize("change", ["sign", "neutral", "stop"])
def test_detect_corruption(fixture_data, change):
    ref, rows = fixture_data
    if change == "sign":
        rows[1]["sign"] *= -1
    elif change == "neutral":
        ref["neutral"]["side"][0] = ref["side"][0]
    else:
        ref["stopping"]["partial"] = 50
    with pytest.raises(AssertionError):
        check_fixture(ref, rows)

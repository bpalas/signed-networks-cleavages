import zipfile

from signed_roles.builders.netzschleuder import NetzschleuderConfig, build_netzschleuder_network


def write_archive(path, nodes, edges):
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("nodes.csv", nodes)
        archive.writestr("edges.csv", edges)


def config(**overrides):
    base = {"network_id": "toy", "collection": "toy", "domain": "test", "relation": "test", "sign_column": "weight"}
    return NetzschleuderConfig(**{**base, **overrides})


def test_directed_records_collapse_by_summed_sign(tmp_path):
    write_archive(
        tmp_path / "toy.csv.zip",
        "# index, name\n0,a\n1,b\n2,c\n",
        "# source, target, weight\n0,1,1\n1,0,1\n0,2,1\n2,0,-1\n1,2,-1\n",
    )
    net, periods = build_netzschleuder_network(config(label_column="name"), tmp_path, "test")
    assert net.labels == ["a", "b", "c"]
    edges = {(r.u, r.v): (r.sign, r.weight) for r in net.edges.itertuples()}
    assert edges == {(0, 1): (1, 2.0), (1, 2): (-1, 1.0)}
    assert list(periods["label"]) == ["static"]


def test_threshold_mode_and_file_periods(tmp_path):
    for name, weights in [("S2", "0.9,0.2"), ("S10", "0.3,0.5")]:
        w1, w2 = weights.split(",")
        write_archive(
            tmp_path / f"{name}.csv.zip",
            "# index, icpsr\n0,100\n1,200\n2,300\n",
            f"# source, target, weight\n0,1,{w1}\n1,2,{w2}\n",
        )
    cfg = config(sign_mode="threshold", threshold=0.5, period="file", label_column="icpsr")
    net, periods = build_netzschleuder_network(cfg, tmp_path, "test")
    assert list(periods["label"]) == ["S2", "S10"]
    rows = sorted((r.t, r.u, r.v, r.sign) for r in net.edges.itertuples())
    assert rows == [(0, 0, 1, 1), (0, 1, 2, -1), (1, 0, 1, -1)]


def test_missing_labels_are_not_merged_across_files(tmp_path):
    for name in ("S1", "S2"):
        write_archive(tmp_path / f"{name}.csv.zip", "# index, name\n0,\n1,\n", "# source, target, weight\n0,1,-1\n")
    net, _ = build_netzschleuder_network(config(period="file", label_column="name"), tmp_path, "test")
    assert sorted(net.labels) == ["S1:0", "S1:1", "S2:0", "S2:1"]

"""Build parity graphs and reference outputs from the thesis code.

Run from a Python that can import both packages, e.g. on Windows:

    $env:PYTHONPATH = "\\\\wsl.localhost\\Ubuntu\\home\\benjamin\\projects\\signed-networks-roles\\python"
    python tests/parity/make_reference.py --thesis-repo C:/path/to/tesis-msc-datascience
"""

import argparse
import subprocess
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.ipc as ipc

from signed_roles.builders.synthetic import PlantedRolesConfig, generate
from signed_roles.network import SignedNetwork
from tesis.core.plane import plane_roles
from tesis.detectors.eigensign import run_eigensign
from tesis.metrics.temporal import compute_kappa

HERE = Path(__file__).resolve().parent
MIN_DEG = 5


def largest_component(edges: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    g = nx.Graph()
    g.add_edges_from(zip(edges["u"], edges["v"]))
    keep = sorted(max(nx.connected_components(g), key=len))
    relabel = {old: new for new, old in enumerate(keep)}
    sub = edges[edges["u"].isin(relabel) & edges["v"].isin(relabel)].copy()
    sub["u"] = sub["u"].map(relabel)
    sub["v"] = sub["v"].map(relabel)
    return sub[["u", "v", "sign"]], [f"n{old}" for old in keep]


def random_sign_graph(n: int, p: float, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    iu, ju = np.triu_indices(n, k=1)
    keep = rng.random(len(iu)) < p
    sign = np.where(rng.random(keep.sum()) < 0.5, 1, -1)
    return pd.DataFrame({"u": iu[keep], "v": ju[keep], "sign": sign})


def test_graphs() -> dict[str, pd.DataFrame]:
    graphs = {}
    for net_id, n, deg, seed in [("planted-100", 100, 10, 11), ("planted-200", 200, 12, 12),
                                 ("planted-300", 300, 8, 13)]:
        cfg = PlantedRolesConfig(net_id, n_nodes=n, mean_degree=deg, neutral_fraction=0.0, seed=seed)
        net, _ = generate(cfg)
        graphs[net_id] = net.edges[["u", "v", "sign"]]
    graphs["random-150"] = random_sign_graph(150, 0.06, seed=14)
    return graphs


def reference(edges: pd.DataFrame, labels: list[str]) -> tuple[pd.DataFrame, dict]:
    g = nx.Graph()
    g.add_nodes_from(labels)
    for u, v, s in edges.itertuples(index=False):
        g.add_edge(labels[u], labels[v], sign=int(s))
    eig = run_eigensign(g)
    order = list(g.nodes())
    A = nx.to_numpy_array(g, nodelist=order, weight="sign")
    roles = plane_roles(A, order, eig.x, min_deg=MIN_DEG)
    side = pd.DataFrame({"label": order, "side": eig.x.astype(int)})
    per_node = side.merge(
        roles[["actor", "degree", "g", "p_obs", "p_norm", "rol_plano"]],
        left_on="label", right_on="actor", how="left",
    ).drop(columns="actor")
    per_node["node"] = per_node["label"].map({lab: i for i, lab in enumerate(labels)})
    scalars = {"lambda_1": eig.lambda_max, "kappa": compute_kappa(A)}
    return per_node.sort_values("node"), scalars


def write_arrow(table: pa.Table, path: Path) -> None:
    with pa.OSFile(str(path), "wb") as sink, ipc.new_file(sink, table.schema) as w:
        w.write_table(table)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--thesis-repo", type=Path, required=True)
    args = parser.parse_args()
    commit = subprocess.run(
        ["git", "-C", str(args.thesis_repo), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()

    graphs_dir, ref_dir = HERE / "graphs", HERE / "reference"
    graphs_dir.mkdir(exist_ok=True)
    ref_dir.mkdir(exist_ok=True)
    for net_id, raw in test_graphs().items():
        edges, labels = largest_component(raw)
        meta = {"network_id": net_id, "domain": "parity", "source": "make_reference.py",
                "builder": "tests/parity/make_reference.py"}
        SignedNetwork.from_edges(edges, labels, meta).write(graphs_dir)
        per_node, scalars = reference(edges, labels)
        table = pa.Table.from_pandas(per_node, preserve_index=False)
        table = table.replace_schema_metadata(
            {"thesis_commit": commit, "min_deg": str(MIN_DEG),
             **{k: repr(float(v)) for k, v in scalars.items()}}
        )
        write_arrow(table, ref_dir / f"{net_id}.axis_roles.arrow")
        print(f"{net_id}: {len(labels)} nodes, {len(edges)} edges, "
              f"lambda_1={scalars['lambda_1']:.4f}, kappa={scalars['kappa']:.4f}")


if __name__ == "__main__":
    main()

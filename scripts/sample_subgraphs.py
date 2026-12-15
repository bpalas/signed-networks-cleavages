"""Local subgraphs of increasing size: breadth-first balls from random seeds.

Each (network, size) becomes one SignedNetwork whose periods are independent
replicates, so the Julia batch scripts score every replicate separately.
"""

import argparse
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from signed_roles.network import SignedNetwork
from signed_roles.paths import DATA_PROCESSED


def adjacency(edges: pd.DataFrame, n: int) -> csr_matrix:
    u, v = edges["u"].to_numpy(), edges["v"].to_numpy()
    return csr_matrix((np.ones(2 * len(u)), (np.r_[u, v], np.r_[v, u])), shape=(n, n))


def bfs_ball(adj: csr_matrix, seed: int, size: int, rng: np.random.Generator) -> np.ndarray | None:
    seen = {seed}
    order = [seed]
    queue = deque([seed])
    while queue and len(order) < size:
        node = queue.popleft()
        neighbors = adj.indices[adj.indptr[node]:adj.indptr[node + 1]].copy()
        rng.shuffle(neighbors)
        for nb in neighbors:
            if nb not in seen:
                seen.add(nb)
                order.append(nb)
                queue.append(nb)
                if len(order) == size:
                    break
    return np.array(order) if len(order) == size else None


def main() -> None:
    parser = argparse.ArgumentParser(description="BFS-ball subgraphs of increasing size")
    parser.add_argument("network", type=Path, help="path to <network>.edges.arrow (static)")
    parser.add_argument("--sizes", type=int, nargs="+", required=True)
    parser.add_argument("--replicates", type=int, default=30)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    net = SignedNetwork.read(args.network)
    edges = net.edges[net.edges["t"] == 0][["u", "v", "sign", "weight"]]
    n = net.n_nodes
    adj = adjacency(edges, n)
    rng = np.random.default_rng(args.seed)
    source_id = net.meta["network_id"]
    candidates = np.flatnonzero(np.diff(adj.indptr) > 0)

    for size in args.sizes:
        frames, rows = [], []
        attempts = 0
        while len(frames) < args.replicates and attempts < 20 * args.replicates:
            attempts += 1
            nodes = bfs_ball(adj, int(rng.choice(candidates)), size, rng)
            if nodes is None:
                continue
            inside = np.zeros(n, dtype=bool)
            inside[nodes] = True
            sub = edges[inside[edges["u"].to_numpy()] & inside[edges["v"].to_numpy()]].copy()
            sub["t"] = len(frames)
            frames.append(sub)
            rows.append({"t": len(rows), "size": size, "edges": len(sub), "frac_negative": float((sub["sign"] < 0).mean())})
        network_id = f"{source_id}-ball{size}"
        meta = {"network_id": network_id, "domain": "subgraphs", "source": source_id,
                "builder": "scripts/sample_subgraphs.py", "sampler": "bfs-ball", "size": str(size)}
        sample = SignedNetwork.from_edges(pd.concat(frames, ignore_index=True), list(net.labels), meta)
        out_dir = DATA_PROCESSED / "subgraphs"
        sample.write(out_dir)
        table = pd.DataFrame(rows)
        table.to_parquet(out_dir / f"{network_id}.periods.parquet", index=False)
        print(f"{network_id}: {len(table)} replicates, mean edges {table.edges.mean():.0f}, "
              f"frac_negative {table.frac_negative.mean():.3f}", flush=True)


if __name__ == "__main__":
    main()

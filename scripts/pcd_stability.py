"""Measure label instability and exact Cl4 disagreement on static R4 fixtures."""

import argparse
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
from scipy.stats import hypergeom
from signed_roles.cl1 import run_cl1
from signed_roles.paths import ROOT

NETWORKS = [
    ROOT / "tests/parity/graphs" / f"{name}.edges.arrow"
    for name in ("planted-100", "planted-200", "planted-300", "random-150")
]
SEEDS = [*range(42, 47), *range(100, 200)]


def generate(out):
    out.mkdir(parents=True, exist_ok=False)
    subprocess.run(
        [
            "julia",
            "--project=julia/SignedRoles",
            "-t",
            "1",
            "julia/stability.jl",
            str(out.resolve() / "julia.csv"),
            *NETWORKS,
        ],
        cwd=ROOT,
        check=True,
    )
    generate_rust(out)


def generate_rust(out):
    frames = []
    for seed in SEEDS:
        # The CLI requires one null draw. Only observed sides enter this analysis.
        folder = run_cl1(NETWORKS, out / f"seed-{seed}", reps=1, pcd_seed=seed)
        table = pa.ipc.open_file(str(folder / "sides.arrow")).read_all().to_pandas()
        if not table.t.eq(0).all():
            raise ValueError("expected static fixture")
        frames.append(table.drop(columns="t").assign(seed=seed))
    pd.concat(frames).to_csv(out / "rust.csv", index=False)


def exact_p(x, group):
    """Upper tail of best-orientation matches with fixed assigned margins."""
    assigned = x != 0
    n = assigned.sum(axis=1)
    a = (assigned & group).sum(axis=1)
    b = (x > 0).sum(axis=1)
    k = ((x > 0) & group).sum(axis=1)
    if np.any(np.minimum(a, n - a) < 5):
        raise ValueError("insufficient Cl4 coverage")
    hits = n - a - b + 2 * k
    high = np.maximum(hits, n - hits)
    # K ~ Hypergeom(n, a, b). Count both tails once, including ties.
    lo = (a + b - high) // 2
    hi = (high - n + a + b + 1) // 2
    return np.where(hi <= lo, 1.0, hypergeom.cdf(lo, n, a, b) + hypergeom.sf(hi - 1, n, a, b))


def orient(x, y):
    flip = np.sum(x * y, axis=1) < 0
    return np.where(flip[:, None], -y, y)


def stability(train):
    # For +/-1/0, equal labels include shared neutrals under both orientations.
    agreement = np.maximum(
        (train[:, None] == train).sum(axis=2), (train[:, None] == -train).sum(axis=2)
    )
    reference = train[agreement.sum(axis=1).argmax()]
    aligned = orient(reference, train)
    return np.maximum.reduce([(aligned == label).mean(axis=0) for label in (-1, 0, 1)])


def pol_e(x, edges, nodes):
    u = nodes.get_indexer(edges.u)
    v = nodes.get_indexer(edges.v)
    if min(u.min(), v.min()) < 0:
        raise ValueError("missing active node")
    relation = x[:, u] * x[:, v]
    return (relation * edges.sign.to_numpy()).sum(axis=1) / np.count_nonzero(relation, axis=1)


def evaluate(name, x, group, pol, confidence):
    p = exact_p(x, group)
    results = []
    for comparison in ("julia", "rust", "between"):
        if comparison == "between":
            i, j = np.indices((50, 50)).reshape(2, -1)
            j += 50
        else:
            i, j = np.triu_indices(50, 1)
            if comparison == "rust":
                i, j = i + 50, j + 50
        left = x[i]
        right = orient(left, x[j])
        diff = left != right
        change = (p[i] < 0.05) != (p[j] < 0.05)
        gap = np.abs(pol[i] - pol[j])
        close = gap <= 0.005
        for threshold in (0.8, 0.9, 0.95):
            marked = confidence < threshold
            a = exact_p(np.where(marked, left, right), group) < 0.05
            b = exact_p(np.where(marked, right, left), group) < 0.05
            after_left = a != (p[i] < 0.05)
            after_right = b != (p[j] < 0.05)
            results.append(
                {
                    "network": name,
                    "comparison": comparison,
                    "threshold": threshold,
                    "actors": len(marked),
                    "unstable": marked.sum(),
                    "pairs": len(i),
                    "disagreement": diff.mean(),
                    "neutral_change": ((left == 0) != (right == 0)).mean(),
                    "unstable_share": diff[:, marked].sum() / diff.sum() if diff.any() else np.nan,
                    "mean_pol_gap": gap.mean(),
                    "close_pairs": close.sum(),
                    "close_disagreement": diff[close].mean() if close.any() else np.nan,
                    "cl4_changes": change.sum(),
                    "after_copy_left": after_left.sum(),
                    "after_copy_right": after_right.sum(),
                    "new_left": (after_left & ~change).sum(),
                    "new_right": (after_right & ~change).sum(),
                }
            )
    return results


def report(out):
    frames = [pd.read_csv(out / f"{engine}.csv") for engine in ("julia", "rust")]
    rows = []
    review = []
    for path in NETWORKS:
        table = pa.ipc.open_file(str(path)).read_all()
        name = table.schema.metadata[b"network_id"].decode()
        edges = table.to_pandas()
        nodes = pd.Index(np.union1d(edges.u, edges.v))
        group = nodes.to_numpy() < int(table.schema.metadata[b"n_nodes"]) // 2
        panels = []
        for frame in frames:
            panel = frame[frame.network_id == name].pivot(
                index="seed", columns="node", values="side"
            )
            if (
                not panel.columns.equals(nodes)
                or panel.index.tolist() != SEEDS
                or not panel.isin([-1, 0, 1]).all().all()
            ):
                raise ValueError(f"invalid panel for {name}")
            panels.append(panel)
        train = np.vstack([p.loc[100:149] for p in panels])
        test = np.vstack([p.loc[150:199] for p in panels])
        rows.extend(evaluate(name, test, group, pol_e(test, edges, nodes), stability(train)))
        for engine, panel in zip(("julia", "rust"), panels, strict=True):
            for seed, p in zip(SEEDS[:5], exact_p(panel.loc[42:46].to_numpy(), group), strict=True):
                review.append({"network": name, "engine": engine, "seed": seed, "p_exact": p})
    pd.DataFrame(rows).to_csv(out / "stability.csv", index=False, float_format="%.8f")
    pd.DataFrame(review).to_csv(out / "review.csv", index=False, float_format="%.10f")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    if not args.report_only:
        generate(args.out)
    report(args.out)

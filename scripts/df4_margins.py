"""Cl2, conditional on both margins of each held actor-by-item panel."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from pyarrow import ipc
from signed_roles.network import SignedNetwork
from signed_roles.rust_df4 import run_df4

from scripts.df4_profile import partial_conjunction, response_panels
from scripts.margin_transfer import trade
from scripts.un_transfer import holm

VARIANTS = ("raw", "centered")


def project(x):
    x = x[:, np.isfinite(x).any(axis=0)]
    a = np.nan_to_num(x)
    b = np.nan_to_num(x - np.nanmean(x, axis=0))
    w = np.stack([a @ a.T, b @ b.T])
    w[np.abs(w) <= 1e-10] = 0
    return w


def fit(matrices, names=VARIANTS):
    """Use the same unweighted Rust PCD as DF4 alignment, on training layers only."""
    n = matrices.shape[1]
    i, j = np.triu_indices(n, 1)
    sides = np.zeros((len(names), n), dtype=np.int8)
    with TemporaryDirectory() as tmp:
        paths = []
        for name, matrix in zip(names, matrices, strict=True):
            sign = np.sign(matrix[i, j])
            edges = pd.DataFrame({"u": i, "v": j, "sign": sign})
            net = SignedNetwork.from_edges(
                edges.loc[sign != 0],
                list(map(str, range(n))),
                {"network_id": name, "domain": "df4", "source": "train", "builder": "df4_margins"},
            )
            paths.append(net.write(Path(tmp)))
        out = Path(tmp) / "run"
        run_df4(paths, out, reps=1, perm_reps=1)
        df = ipc.open_file(str(out / "sides.arrow")).read_all().to_pandas()
        for k, name in enumerate(names):
            group = df[df.network_id == name]
            sides[k, group.node] = group.side
    return sides


def score(pred, held):
    weights = sum(project(x) for x in held)
    i, j = np.triu_indices(weights.shape[1], 1)
    signs = np.sign(weights[:, i, j])
    valid = (signs != 0) & (pred != 0)
    counts = valid.sum(axis=1)
    if (counts == 0).any():
        raise ValueError("no assigned test pairs")
    return ((signs == pred) & valid).sum(axis=1) / counts, counts


def step(x, rng, sweeps):
    # Uniform matching of actors. Trades on disjoint pairs commute.
    for _ in range(sweeps):
        order = rng.permutation(len(x))
        for a, b in zip(order[: len(x) - 1 : 2], order[1::2], strict=True):
            trade(x.T, a, b, rng)


def trace(sides, held, seed, size, sweeps):
    rng = np.random.default_rng(seed)
    idx = rng.integers(size)
    i, j = np.triu_indices(sides.shape[1], 1)
    pred = sides[:, i] * sides[:, j]
    scores = np.empty((size, 2))
    counts = np.empty((size, 2), int)
    scores[idx], counts[idx] = score(pred, held)
    for direction, steps in [(-1, idx), (1, size - 1 - idx)]:
        states = [x.copy() for x in held]
        for k in range(1, steps + 1):
            for x in states:
                step(x, rng, sweeps)
            pos = idx + k * direction
            scores[pos], counts[pos] = score(pred, states)
    return scores, counts, idx


def run(dataset, size, sweeps, seed):
    panels = response_panels(dataset)
    topics = sorted({k for _, k in panels})
    reference = (
        pd.read_csv("docs/research/profile-units.csv")
        .query("clause=='cl2'")
        .set_index(["network_id", "unit"])
    )
    for h, topic in enumerate(topics):
        held = [x for (_, k), x in panels.items() if k == topic]
        train = 0
        for k in topics:
            if k != topic:
                for (_, name), x in panels.items():
                    if name == k:
                        train = train + project(x)
        sides = fit(train)
        scores, counts, idx = trace(sides, held, seed + h, size, sweeps)
        for j, v in enumerate(VARIANTS):
            ref = reference.loc[(dataset + "-" + v, topic)]
            obs = scores[idx, j]
            if abs(obs - ref.obs) > 5.1e-6:
                raise ValueError(f"PCD mismatch {dataset} {v} {topic}: {obs} vs {ref.obs}")
            yield {
                "dataset": dataset,
                "topic": topic,
                "variant": v,
                "seed": seed + h,
                "size": size,
                "sweeps": sweeps,
                "pairs": counts[idx, j],
                "min_pairs": counts[:, j].min(),
                "max_pairs": counts[:, j].max(),
                "observed": obs,
                "edge_excess": ref.excess,
                "reference": scores[:, j].mean(),
                "excess": obs - scores[:, j].mean(),
                "p": (scores[:, j] >= obs - 1e-12).mean(),
                "distinct": len(np.unique(scores[:, j])),
            }


def summarize(rows):
    """Require both projections and both runs on each held layer."""
    out = []
    for dataset, group in rows.groupby("dataset"):
        table = group.pivot(index="topic", columns=["variant", "sweeps"], values="p")
        if (
            set(table.columns) != set(pd.MultiIndex.from_product([VARIANTS, [2, 4]]))
            or table.isna().any().any()
        ):
            raise ValueError("incomplete sensitivity grid")
        units = table.max(axis=1)
        weakest = group.groupby("topic").excess.min()
        out.append(
            {
                "dataset": dataset,
                "layers": len(units),
                "required": len(units) // 2 + 1,
                "edge_delta": group.groupby("topic").edge_excess.min().median(),
                "conditional_delta": weakest.median(),
                "min_delta": weakest.min(),
                "p_majority": partial_conjunction(units),
            }
        )
    summary = pd.DataFrame(out)
    summary["holm"] = holm(summary.p_majority.to_numpy())
    return summary


def reproduce(folder):
    folder.mkdir(exist_ok=False, parents=True)
    rows = []
    for dataset in ("senate", "un", "movies"):
        for i in (1, 2):
            rows.extend(run(dataset, 400, 2 * i, 1701 + 1000 * i))
    frame = pd.DataFrame(rows)
    frame.to_csv(folder / "cl2-margins.csv", index=False, float_format="%.9g")
    summarize(frame).to_csv(folder / "cl2-summary.csv", index=False, float_format="%.9g")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    reproduce(p.parse_args().output)

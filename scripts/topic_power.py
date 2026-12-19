"""Paired one-axis calibration and two-axis power on the Chilean topic panels."""

import argparse
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import eigsh
from signed_roles.annotations import read_companion

METHODS = ("pooled_ratio", "standard", "regularized")


def adjacency(layer, signs, n):
    upper = csr_matrix((signs.astype(float), (layer.u, layer.v)), shape=(n, n))
    return upper + upper.T


def leading(matrix, count):
    # Fixed generic start avoids drawing from the simulation stream.
    start = np.random.default_rng(123).standard_normal(matrix.shape[0])
    return eigsh(matrix, k=count, which="LA", v0=start, tol=1e-9)


def pooled_ratio(matrix):
    values, _ = leading(matrix, 2)
    return max(0, values[0]) / values[1]


def positions(matrix, panel):
    degree = abs(matrix).sum(axis=1).A1
    active = degree > 0
    layer = matrix[active][:, active]
    degree = degree[active]
    axes = []
    for offset in (0, degree.mean()):
        scale = 1 / np.sqrt(degree + offset)
        normalized = diags(scale) @ layer @ diags(scale)
        values, vectors = leading(normalized, 2)
        if values[1] - values[0] <= np.sqrt(np.finfo(float).eps):
            raise ValueError("Unidentified layer axis")
        axes.append((scale * vectors[:, -1])[panel[active]])
    return np.array(axes)


def dimensions(axes):
    # Layer × estimator × actor, with the same actors in every layer.
    centered = axes - axes.mean(axis=2, keepdims=True)
    lengths = np.linalg.norm(centered, axis=2, keepdims=True)
    if np.any(lengths < 1e-12):
        raise ValueError("Constant panel scores")
    unit = (centered / lengths).transpose(1, 0, 2)
    gram = unit @ unit.transpose(0, 2, 1) / len(axes)
    return 1 / np.sum(gram**2, axis=(1, 2))


def experiment(layers, panel, rng, calibration, trials):
    n = len(panel)
    observed = [adjacency(g, g.sign, n) for g in layers]
    pooled = sum(observed)
    _, vectors = leading(pooled, 1)
    sides = np.where(vectors[:, 0] >= 0, 1, -1)
    expected = [sides[g.u] * sides[g.v] for g in layers]
    errors = [np.mean(g.sign != sign) for g, sign in zip(layers, expected, strict=True)]
    obs_axes = np.stack([positions(a, panel) for a in observed])
    actual = np.r_[pooled_ratio(pooled), dimensions(obs_axes)]
    null = []
    alternatives = []
    for rep in range(calibration + trials):
        graphs = []
        for g, sign, rate in zip(layers, expected, errors, strict=True):
            noisy = sign * np.where(rng.random(len(g)) < rate, -1, 1)
            graphs.append(adjacency(g, noisy, n))
        total = sum(graphs)
        axes = np.stack([positions(a, panel) for a in graphs])
        null.append(np.r_[pooled_ratio(total), dimensions(axes)])
        if rep < calibration:
            continue
        # Switching B -> S B S preserves absolute degrees and maps v -> S v.
        # Recenter after switching. The pooled graph needs a fresh eigensolve.
        switch = rng.choice([-1.0, 1.0], n)
        transform = diags(switch)
        scores = []
        for j, graph in enumerate(graphs):
            changed = total - graph + transform @ graph @ transform
            mixed = axes.copy()
            mixed[j] *= switch[panel]
            scores.append(np.r_[pooled_ratio(changed), dimensions(mixed)])
        alternatives.append(scores)
    reference = np.asarray(null[:calibration])

    def pvalue(score):
        return (1 + (reference >= score[..., None, :]).sum(axis=-2)) / (calibration + 1)

    false_positive = (pvalue(np.asarray(null[calibration:])) <= 0.05).mean(axis=0)
    power = (pvalue(np.asarray(alternatives)) <= 0.05).mean(axis=0)
    for i, method in enumerate(METHODS):
        for j, layer in enumerate(layers):
            yield {
                "method": method,
                "changed_topic": layer.topic.iloc[0],
                "flip_rate": errors[j],
                "observed": actual[i],
                "null_mean": reference[:, i].mean(),
                "p_model": pvalue(actual)[i],
                "false_positive": false_positive[i],
                "power": power[j, i],
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("networks", type=Path, nargs="+")
    parser.add_argument("--calibration", type=int, default=199)
    parser.add_argument("--trials", type=int, default=100)
    args = parser.parse_args()
    if args.calibration < 19 or args.trials < 1:
        parser.error("need at least 19 calibration draws and one trial")
    rows = []
    for path in sorted(args.networks):
        data = read_companion(path, "topics")
        n = max(data.u.max(), data.v.max()) + 1
        panel = np.ones(n, dtype=bool)
        for _, layer in data.groupby(["t", "topic"]):
            panel &= np.bincount(np.r_[layer.u, layer.v], minlength=n) >= 3
        if panel.sum() < 3:
            raise ValueError(f"Insufficient common panel in {path}")
        for year, window in data.groupby("t"):
            layers = [g for _, g in window.groupby("topic")]
            if len(layers) != 3:
                raise ValueError("Expected a three-topic panel")
            rng = np.random.default_rng([42, year, zlib.crc32(path.name.encode())])
            for row in experiment(layers, panel, rng, args.calibration, args.trials):
                rows.append(
                    dict(network=path.name.split(".")[0], year=year, actors=panel.sum(), **row)
                )
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.6f"), end="")


if __name__ == "__main__":
    main()

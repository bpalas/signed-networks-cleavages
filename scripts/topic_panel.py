"""Hold eligible source actors and transfer directions fixed across the three periods."""

from itertools import permutations

import numpy as np
import pandas as pd

from scripts.topic_transfer import OUT, YEARS, draws, eligible_pairs, load_topics, transfer
from scripts.un_transfer import holm


def fixed_panels(panels, topics):
    fixed = {}
    for topic in topics:
        ids = sorted(set.intersection(*(set(panels[y, topic].index) for y in YEARS)))
        if len(ids) >= 20:
            for year in YEARS:
                fixed[year, topic] = panels[year, topic].loc[ids]
    return fixed


def weighted_accuracy(test, panel, weights, ids):
    i, j = (ids.get_indexer(test[k]) for k in ("i", "j"))
    assert min(i.min(), j.min()) >= 0
    w = weights[:, i] * weights[:, j]
    correct = (test.i.map(panel.z) * test.j.map(panel.z) == test.sign).to_numpy()
    result = np.zeros(len(weights))
    for sign in [-1, 1]:
        mask = test.sign.to_numpy() == sign
        result += (w[:, mask] @ correct[mask]) / w[:, mask].sum(axis=1) / 2
    return result


def analyze(edges, panels, topics):
    fixed = fixed_panels(panels, topics)
    ids = pd.Index(sorted(set().union(*(p.index for p in fixed.values()))))
    weights = np.random.default_rng(432).exponential(size=(9999, len(ids)))
    rng = np.random.default_rng(431)
    zs = {k: draws(p, rng) for k, p in fixed.items()}
    rows, scores, boots = [], [], []
    for a, b in permutations(topics, 2):
        if (YEARS[0], a) not in fixed:
            continue
        cross = []
        for y in YEARS:
            p = fixed[y, a]
            source, target = edges[y, a], edges[y, b]
            row, score = transfer(source, target, p, zs[y, a])
            if score is None:
                break
            test, _, _ = eligible_pairs(source, target, p)
            cross.append(
                (
                    {
                        "year": y,
                        "source": a,
                        "target": b,
                        "pool": len(p),
                        "active": len(np.union1d(test.i, test.j)),
                        **row,
                    },
                    score,
                    weighted_accuracy(test, p, weights, ids),
                )
            )
        if len(cross) == len(YEARS):
            rows.extend(r for r, _, _ in cross)
            scores.append([v for _, v, _ in cross])
            boots.append([w for _, _, w in cross])
    if len(scores) < 2:
        raise ValueError("At least two complete directions required")
    scores = np.array(scores)
    avg = scores.mean(axis=0)
    diff = scores[:, :, 0] - scores[:, :, 1:].mean(axis=2)
    omitted = (diff.sum(axis=0) - diff) / (len(scores) - 1)
    summary = pd.DataFrame(
        {
            "year": YEARS,
            "accuracy": avg[:, 0],
            "null": avg[:, 1:].mean(axis=1),
            "gain": diff.mean(axis=0),
            "worst_omit_gain": omitted.min(axis=0),
            "p": (avg >= avg[:, 0, None] - 1e-12).mean(axis=1),
        }
    )
    summary["holm"] = holm(summary.p)
    boot = np.mean(boots, axis=0)
    contrasts = []
    for k in [0, 2]:
        lo, hi = np.quantile(boot[1] - boot[k], [0.025, 0.975])
        contrasts.append(
            {
                "middle": YEARS[1],
                "other": YEARS[k],
                "change": avg[1, 0] - avg[k, 0],
                "low": lo,
                "high": hi,
            }
        )
    return {
        "directions": pd.DataFrame(rows),
        "summary": summary,
        "contrasts": pd.DataFrame(contrasts),
    }


if __name__ == "__main__":
    edges, panels, _, topics = load_topics()
    for name, frame in analyze(edges, panels, topics).items():
        print(frame.to_string(index=False))
        frame.to_csv(OUT / f"04-{name}.csv", index=False, float_format="%.8f")

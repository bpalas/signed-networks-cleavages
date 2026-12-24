"""Retrospective Chile control and planted-neutral benchmark for experiment 05."""

import numpy as np
import pandas as pd

from scripts.panel_communities import communities
from scripts.panel_topics import OUT
from scripts.topic_panel import fixed_panels
from scripts.topic_transfer import eligible_pairs, load_topics


def synthetic():
    """Equal opportunity to observe each node, irrespective of its neutral label."""
    rows = []
    rng = np.random.default_rng(56)
    for fraction in [0.1, 0.3]:
        for noise in [0.1, 0.3]:
            for rep in range(30):
                n = 240
                z = np.zeros(n, int)
                m = round(n * (1 - fraction))
                z[:m:2] = 1
                z[1:m:2] = -1
                rng.shuffle(z)
                a = np.outer(z, z)
                a = np.where(a == 0, rng.choice([-1, 1], (n, n)), a)
                a = np.triu(
                    a * (rng.random((n, n)) < 0.08) * np.where(rng.random((n, n)) < noise, -1, 1), 1
                )
                for method, p in communities(a + a.T).items():
                    tp = ((p == 0) & (z == 0)).sum()
                    predicted = (p == 0).sum()
                    rows.append(
                        {
                            "neutral_share": fraction,
                            "flip": noise,
                            "rep": rep,
                            "algorithm": method,
                            "precision": tp / predicted if predicted else np.nan,
                            "recall": tp / (z == 0).sum(),
                            "f1": 2 * tp / (predicted + (z == 0).sum()),
                            "predicted_neutral": predicted / n,
                            "accuracy": max((p == z).mean(), (-p == z).mean()),
                        }
                    )
    return pd.DataFrame(rows)


def chile():
    edges, panels, _, topics = load_topics()
    fixed = fixed_panels(panels, topics)
    ref = pd.read_csv(OUT.parent / "04-directions.csv")
    rows = []
    for key, targets in ref.groupby(["year", "source"]):
        source = edges[key]
        g = source[source.sign != 0]
        deg = pd.concat([g.i, g.j]).value_counts()
        ids = deg[deg >= 5].sort_index().index
        i, j = [ids.get_indexer(g[k]) for k in ("i", "j")]
        ok = (i >= 0) & (j >= 0)
        graph = np.zeros((len(ids), len(ids)))
        graph[i[ok], j[ok]] = g.sign.to_numpy()[ok]
        models = communities(graph + graph.T)
        for r in targets.itertuples():
            test, _, _ = eligible_pairs(source, edges[r.year, r.target], fixed[key])
            i, j = [ids.get_indexer(test[k]) for k in ("i", "j")]
            assert min(i.min(), j.min()) >= 0
            y = test.sign.to_numpy()
            for name, z in models.items():
                pred = z[i] * z[j]
                score = 0.5 + 0.25 * (pred[y == 1].mean() - pred[y == -1].mean())
                if name == "axis":
                    assert np.isclose(score, r.accuracy)
                rows.append(
                    {
                        "year": r.year,
                        "source": r.source,
                        "target": r.target,
                        "algorithm": name,
                        "coverage": (pred != 0).mean(),
                        "score": score,
                    }
                )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    for name, table in [("chile", chile()), ("synthetic", synthetic())]:
        print(table.groupby("algorithm").mean(numeric_only=True).round(3).to_string())
        table.to_csv(OUT / f"{name}.csv", index=False, float_format="%.8f")

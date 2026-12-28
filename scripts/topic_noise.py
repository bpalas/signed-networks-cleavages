"""Sensitivity of experiment 04 to corruption of the observed source network."""

import numpy as np
import pandas as pd

from scripts.topic_panel import fixed_panels
from scripts.topic_quality import DATA
from scripts.topic_transfer import OUT, YEARS, eligible_pairs, load_topics
from scripts.un_transfer import axis, side

REPS = 300


def refit(n, i, j, sign):
    """Same fit as chile_v5 on nonzero undirected edges, avoiding the full dense graph."""
    active = sign != 0
    degree = np.bincount(np.r_[i[active], j[active]], minlength=n)
    keep = degree >= 5
    idx = np.cumsum(keep) - 1
    m = active & keep[i] & keep[j]
    a, b = idx[i[m]], idx[j[m]]
    graph = np.zeros((keep.sum(), keep.sum()))
    graph[a, b] = graph[b, a] = sign[m]
    z = np.zeros(n)
    z[keep] = side(axis(graph))
    return z


def assess(y, original, pred):
    ok = pred != 0
    w = np.where(y > 0, 0.5 / (y > 0).sum(), 0.5 / (y < 0).sum())
    baseline = (original == y).astype(float)
    retained = np.where(ok, baseline, 0.5)
    scored = np.where(ok, pred == y, 0.5)
    paired = matched = np.nan
    if len(np.unique(y[ok])) == 2:
        paired, matched = [
            np.mean([v[ok & (y == s)].mean() for s in (-1, 1)]) for v in [scored, baseline]
        ]
    return [
        ok.mean(),
        w @ baseline,
        w @ scored,
        w @ (retained - baseline),
        w @ (scored - retained),
        paired,
        matched,
    ]


def cases(names, i, j, z, minimum, exclusions, rng):
    yield "base", 0, z
    for label, excluded in exclusions.items():
        drop = names.isin(excluded)
        yield label, 0, np.where(drop[i] | drop[j], 0, z)
    for rep in range(REPS):
        u, v = rng.random((2, len(z)))
        for pct in (10, 25, 50):
            yield f"drop_{pct}", rep, np.where(u < pct / 100, 0, z)
        for pct in (5, 10):
            yield f"flip_{pct}", rep, np.where(v < pct / 100, -z, z)
        s = z.copy()
        s[rng.choice(len(z), len(z) - minimum, replace=False)] = 0
        yield "equal_edges", rep, s


def simulate(edges, panels, topics, ref, exclusions):
    fixed = fixed_panels(panels, topics)
    rng = np.random.default_rng(433)
    rows = []
    for source, t in ref.groupby("source"):
        minimum = min((edges[y, source].sign != 0).sum() for y in YEARS)
        for y, targets in t.groupby("year"):
            train = edges[y, source]
            p = fixed[y, source]
            g = train[train.sign != 0]
            names = pd.Index(np.union1d(g.i, g.j))
            i, j = [names.get_indexer(g[k]) for k in ("i", "j")]
            tests = []
            for r in targets.itertuples():
                b, _, _ = eligible_pairs(train, edges[y, r.target], p)
                lft, rgt = [names.get_indexer(b[k]) for k in ("i", "j")]
                truth = b.sign.to_numpy()
                old = (b.i.map(p.z) * b.j.map(p.z)).to_numpy()
                assert np.isclose(assess(truth, old, old)[1], r.accuracy)
                tests.append((lft, rgt, truth, old))
            for label, rep, sign in cases(names, i, j, g.sign.to_numpy(), minimum, exclusions, rng):
                z = refit(len(names), i, j, sign)
                for lft, rgt, truth, old in tests:
                    pred = z[lft] * z[rgt]
                    if label == "base":
                        np.testing.assert_array_equal(pred, old)
                    rows.append(
                        [y, label, rep, len(g), np.count_nonzero(sign), *assess(truth, old, pred)]
                    )
    table = pd.DataFrame(
        rows,
        columns=[
            "year",
            "case",
            "rep",
            "before",
            "after",
            "coverage",
            "base",
            "score",
            "lost",
            "changed",
            "paired",
            "matched_base",
        ],
    )
    group = table.groupby(["year", "case", "rep"])
    assert group.size().eq(4).all()
    avg = group.mean()
    avg.loc[group.paired.count() < 4, ["paired", "matched_base"]] = np.nan
    avg["matched_change"] = avg.paired - avg.matched_base
    summary = avg.groupby(level=["year", "case"])
    out = summary.mean()
    out["runs"] = summary.size()
    out["paired_runs"] = summary.paired.count()
    out["q025"] = summary.score.quantile(0.025)
    out["q975"] = summary.score.quantile(0.975)
    return out.reset_index()


if __name__ == "__main__":
    labels = pd.read_csv(DATA.parents[2] / "results/analysis_entity_ambiguity.csv")
    flagged = labels.tipo_nodo.isin(["rol", "colectivo_gobierno"]) | labels.ambiguedad.eq(
        "homonimo_conocido"
    )
    exclusions = {
        "flagged": set(labels.actor[flagged]),
        "extended": set(labels.actor[flagged | labels.ambiguedad.eq("variantes_multiples")]),
    }
    edges, panels, _, topics = load_topics()
    out = simulate(edges, panels, topics, pd.read_csv(OUT / "04-directions.csv"), exclusions)
    print(out.round(4).to_string(index=False))
    out.to_csv(OUT / "04-noise.csv", index=False, float_format="%.8f")

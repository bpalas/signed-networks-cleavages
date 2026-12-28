"""Exploratory cross-topic transfer on the public Chilean network."""

from pathlib import Path

import numpy as np
import pandas as pd

from scripts.chile_v5 import fit
from scripts.un_transfer import holm

OUT = Path("docs/research/experiments")
YEARS = (2014, 2018, 2022)
N = 999


def draws(panel, rng):
    z = np.tile(panel.z.to_numpy().astype(np.int8), (N + 1, 1))
    for s in panel.strata.unique():
        m = panel.strata.to_numpy() == s
        z[1:, m] = rng.permuted(z[1:, m], axis=1)
    return z


def eligible_pairs(a, b, p):
    target = b[b.sign != 0]
    unseen = ~pd.MultiIndex.from_frame(target[["i", "j"]]).isin(
        pd.MultiIndex.from_frame(a[["i", "j"]])
    )
    i, j = [p.index.get_indexer(target[k]) for k in ("i", "j")]
    ok = unseen & (i >= 0) & (j >= 0)
    return target.loc[ok], len(target), int(unseen.sum())


def transfer(a, b, p, z):
    test, total, unseen = eligible_pairs(a, b, p)
    i, j = [p.index.get_indexer(test[k]) for k in ("i", "j")]
    y = test.sign.to_numpy()
    counts = [int(sum(y == s)) for s in (-1, 1)]
    row = {"total": total, "unseen": unseen, "negative": counts[0], "positive": counts[1]}
    if min(counts) < 10:
        return row, None
    pred = z[:, i] * z[:, j]
    ba = sum((pred[:, y == s] == s).mean(axis=1) for s in (-1, 1)) / 2
    return dict(row, accuracy=ba[0], null=ba[1:].mean()), ba


def spectrum(x):
    e = np.linalg.eigvalsh(x.swapaxes(-1, -2) @ x)
    p = e / e.sum(axis=-1, keepdims=True)
    return p[..., -1], 1 / (p * p).sum(axis=-1)


def load_topics():
    d = pd.read_parquet("../signed-cleavage-chile/data/mart/signed_network.parquet")
    d["year"] = 2014 + (d.semester.str[:4].astype(int) - 2014) // 4 * 4
    d[["i", "j"]] = np.sort(d[["actor_1", "actor_2"]].to_numpy(), axis=1)
    d["sign"] = d.n_pos.astype(int) - d.n_neg.astype(int)
    g = (
        d[(d.i != d.j) & d.year.isin(YEARS)]
        .groupby(["year", "macro_topic", "i", "j"])
        .sign.sum()
        .reset_index()
    )
    g.sign = np.sign(g.sign)
    edges, panels = {}, {}
    audit = []
    for key, t in g.groupby(["year", "macro_topic"]):
        edges[key] = t
        try:
            p = fit(t[t.sign != 0])
            reason = "constant" if p.z.nunique() < 2 else "small" if len(p) < 20 else "ok"
        except ValueError as err:
            p = pd.DataFrame()
            reason = str(err)
        if reason == "ok":
            panels[key] = p
        audit.append({"year": key[0], "topic": key[1], "actors": len(p), "status": reason})
    topics = sorted(
        t
        for t in g.macro_topic.unique()
        if t not in ("otro", "no_politico") and all((y, t) in panels for y in YEARS)
    )
    return edges, panels, audit, topics


def main():
    edges, panels, audit, topics = load_topics()
    rng = np.random.default_rng(430)
    rows, summary = [], []
    for y in YEARS:
        ps = {t: p for (yr, t), p in panels.items() if yr == y}
        zs = {t: draws(p, rng) for t, p in ps.items()}
        ids = pd.Index(sorted(set().union(*(ps[t].index for t in topics))))
        scores = []
        for a, p in ps.items():
            for b, q in ps.items():
                if a == b:
                    continue
                r, v = transfer(edges[y, a], edges[y, b], p, zs[a])
                k = p.index.intersection(q.index)
                u, w = p.z.loc[k], q.z.loc[k]
                corr = (
                    abs(u.corr(w)) if len(k) >= 20 and min(u.nunique(), w.nunique()) > 1 else np.nan
                )
                primary = a in topics and b in topics
                rows.append(
                    dict(
                        year=y,
                        source=a,
                        target=b,
                        primary=primary,
                        shared=len(k),
                        alignment=corr,
                        **r,
                    )
                )
                if primary and v is not None:
                    scores.append(v)
        x = np.zeros((len(ids), len(topics)))
        for j, t in enumerate(topics):
            z = ps[t].z.to_numpy()
            x[ids.get_indexer(ps[t].index), j] = (z - z.mean()) / np.linalg.norm(z - z.mean())
        lead, dim = [], []
        for start in range(0, N + 1, 25):
            batch = np.zeros((25, *x.shape))
            for j, t in enumerate(topics):
                z = zs[t][start : start + 25].astype(float)
                z -= z.mean(axis=1, keepdims=True)
                batch[:, ids.get_indexer(ps[t].index), j] = z / np.linalg.norm(
                    z, axis=1, keepdims=True
                )
            l, h = spectrum(batch)
            lead.extend(l)
            dim.extend(h)
        assert np.allclose(spectrum(x)[0], lead[0])
        for name, v in [("accuracy", np.mean(scores, axis=0)), ("first", np.array(lead))]:
            summary.append(
                {
                    "year": y,
                    "topics": len(topics),
                    "directions": len(scores),
                    "metric": name,
                    "value": v[0],
                    "null": v[1:].mean(),
                    "p": np.mean(v >= v[0] - 1e-12),
                    "dimension": dim[0],
                    "null_dim": np.mean(dim[1:]),
                }
            )
    s = pd.DataFrame(summary)
    s["holm"] = holm(s.p)
    print(topics, s.to_string(index=False))
    for name, table in [
        ("summary", s),
        ("matrix", pd.DataFrame(rows)),
        ("coverage", pd.DataFrame(audit)),
    ]:
        table.to_csv(OUT / f"03-{name}.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    main()

"""Compare open topic runs on identical Chile v5 excerpts, without using relation signs."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path

import numpy as np
import pandas as pd

from scripts.chile_topics import PATTERNS, classify, normalize, read
from scripts.chile_v5 import ROOT


def cosine_mean(vectors):
    """Average similarity over distinct pairs, in linear space and time."""
    n = len(vectors)
    if n < 2:
        return np.nan
    total = vectors.sum(axis=0, dtype=np.float64)
    return (total @ total - n) / (n * (n - 1))


def pair_count(counts):
    return int((counts * (counts - 1) // 2).sum())


def agreement(docs):
    selected = docs[docs.fit & docs.topic.ge(0) & docs.reference.isin(PATTERNS)]
    count = same = expected = 0
    for _, group in selected.groupby("block"):
        pairs = pair_count(group.topic.value_counts())
        if not pairs:
            continue
        count += pairs
        same += pair_count(group.groupby(["reference", "topic"]).size())
        expected += (
            pairs * pair_count(group.reference.value_counts()) / (len(group) * (len(group) - 1) / 2)
        )
    return {
        "tagged": len(selected),
        "comparisons": count,
        "agreement": same / count if count else np.nan,
        "chance": expected / count if count else np.nan,
    }


def find_runs(root, size):
    runs = {}
    for manifest in sorted(root.glob("*/run.json"), key=lambda f: f.stat().st_mtime):
        info = json.loads(manifest.read_text())
        if (
            info["input"]
            or info["documents"] != size
            or info["before"]
            or info["seed"] != 42
            or info["fit_size"] != 30000
        ):
            continue
        key = (info["mask_names"], info["selection"], info["minimum"])
        runs[key] = (manifest.parent, info)
    return runs


def reference_labels(edges):
    """Align a local context with the first linked edge for each document."""
    first = edges.sort_values("doc").drop_duplicates("doc")
    quotes = pd.read_parquet(ROOT / "edges.parquet", columns=["article_id", "evidence_quote"])
    excerpts = quotes.iloc[first.edge_row].reset_index(drop=True)
    if not np.array_equal(excerpts.article_id, first.article_id):
        raise ValueError("Mismatched source article order")
    excerpts["evidence_quote"] = excerpts.evidence_quote.map(normalize)
    del quotes
    cache = read()
    windows = cache.loc[
        cache.article_id.isin(first.article_id), ["article_id", "evidence_quote", "context"]
    ].drop_duplicates()
    del cache
    frame = excerpts.merge(windows, on=["article_id", "evidence_quote"], how="left", validate="m:1")
    if frame.context.isna().any():
        raise ValueError("Missing Chile context")
    return classify(frame.evidence_quote + " | " + frame.context)


def load_vectors(root, key, n):
    parts = sorted((root / "cache" / key).glob("*.npy"))
    vectors = np.concatenate([np.load(f, allow_pickle=False) for f in parts])
    if len(vectors) != n or not np.isfinite(vectors).all():
        raise ValueError("Incomplete embedding cache")
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    if (norms == 0).any():
        raise ValueError("Zero embedding")
    return vectors / norms


def audit(docs, edges, terms, vectors):
    baseline = cosine_mean(vectors)
    groups = {}
    rows = []
    for topic, g in edges[edges.topic >= 0].groupby("topic"):
        ids = g.doc.unique()
        texts = docs.loc[ids]
        actors = pd.concat(
            [g[["doc", k]].rename(columns={k: "actor"}) for k in ("from_aid", "to_aid")]
        )
        actors = actors.drop_duplicates()
        groups[topic] = set(actors.actor)
        pairs = np.sort(g[["from_aid", "to_aid"]].to_numpy(), axis=1)
        dominance = actors.actor.value_counts().max() / len(ids)
        rows.append(
            {
                "topic": topic,
                "terms": terms[topic],
                "documents": len(ids),
                "actors": len(groups[topic]),
                "pairs": len(np.unique(pairs, axis=0)),
                "periods": texts.period.nunique(),
                "blocks": texts.block.nunique(),
                "top_actor": dominance,
                "cohesion": cosine_mean(vectors[ids]) - baseline,
                "review": len(groups[topic]) >= 30
                and texts.block.nunique() == 3
                and dominance <= 0.25,
            }
        )
    table = pd.DataFrame(rows)
    overlap = []
    for a, b in combinations(groups, 2):
        common = len(groups[a] & groups[b])
        overlap.append(
            {"a": a, "b": b, "common": common, "jaccard": common / len(groups[a] | groups[b])}
        )
    words = [w for ts in table.terms for w in ts.split(" · ") if w]
    summary = {
        "clusters": len(table),
        "coverage": table.documents.sum() / len(docs),
        "largest_share": table.documents.max() / table.documents.sum(),
        "review_clusters": int(table.review.sum()),
        "review_coverage": table.loc[table.review, "documents"].sum() / len(docs),
        "cohesion": np.average(table.cohesion, weights=table.documents),
        "diversity": len(set(words)) / len(words) if words else np.nan,
        "median_dominance": table.top_actor.median(),
        "median_jaccard": np.median([x["jaccard"] for x in overlap]) if overlap else np.nan,
        **agreement(docs),
    }
    return summary, rows, overlap


def compare(root, size, full_selection=None):
    runs = find_runs(root, size)
    if full_selection:
        cases = list(product([True], [full_selection], [40, 100]))
    else:
        cases = list(product([False, True], ["eom", "leaf"], [20, 50]))
    missing = [case for case in cases if case not in runs]
    if missing:
        raise ValueError(f"Missing completed runs for {size} documents: {missing}")
    sample, _ = runs[cases[-1]]
    vectors = {}
    cols = ["edge_row", "doc", "article_id", "period", "from_aid", "to_aid", "fit"]
    template = pd.read_parquet(sample / "edge_topics.parquet", columns=cols)
    reference = reference_labels(template)
    summaries, topics, pairs = [], [], []
    cache_keys = {}
    for mask, selection, minimum in cases:
        folder, meta = runs[mask, selection, minimum]
        if meta["cache"] != cache_keys.setdefault(mask, meta["cache"]):
            raise ValueError("Inconsistent text embeddings")
        # Visible and masked texts have their own embeddings.
        if mask not in vectors:
            vectors[mask] = load_vectors(root, meta["cache"], size)
        data = pd.read_parquet(folder / "edge_topics.parquet")
        pd.testing.assert_frame_equal(template, data[cols])
        docs = pd.read_parquet(folder / "documents.parquet").set_index("doc").sort_index()
        docs["reference"] = reference.to_numpy()
        docs["block"] = (docs.period.str[:4].astype(int) - 2014) // 4
        terms = pd.read_csv(folder / "topics.csv").set_index("topic").terms
        summary, rows, overlaps = audit(docs, data, terms, vectors[mask])
        case = {"masked": mask, "selection": selection, "minimum": minimum}
        summaries.append({**case, **summary})
        topics.extend({**case, **row} for row in rows)
        pairs.extend({**case, **row} for row in overlaps)
    return pd.DataFrame(summaries), pd.DataFrame(topics), pd.DataFrame(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=5000)
    parser.add_argument(
        "--full-selection",
        choices=("eom", "leaf"),
        help="Audit both full masked runs at minima 40 and 100",
    )
    args = parser.parse_args()
    base = Path("results/edge_topics")
    out = base / f"audit-{args.size}-{args.full_selection or 'pilot'}"
    out.mkdir(exist_ok=True)
    for name, frame in zip(
        ("experiment_summary", "topic_coverage", "actor_overlap"),
        compare(base, args.size, args.full_selection),
        strict=True,
    ):
        frame.to_csv(out / f"{name}.csv", index=False, float_format="%.6f")

"""Compare open topic configurations on Chile v5 edge evidence and evaluate each one.

Configurations cross name masking with the HDBSCAN cluster selection method:
A visible names + eom, B masked + eom, C visible + leaf, D masked + leaf.
Each run is evaluated for size, coherence, diversity, time coverage and actors,
and for whether its groups gather people, parties, media or reporting formulas
rather than issues. Neither the sign nor the polarity of an edge enters the
texts, the clustering or the topic labels; actor ids are only counted afterwards.

    python -m scripts.edge_topic_experiments run --stage pilot --limit 5000 --minimum 20 50
    python -m scripts.edge_topic_experiments run --stage full --limit 0 --configs B D --minimum 40 100
    python -m scripts.edge_topic_experiments report

Everything is written under results/edge_topics (ignored by git). Texts, embeddings
and run folders stay there. Every step is cached, so a repeated command resumes.
A stage fixes --limit, --fit-size, --seed and the device. To change any of them, for
example to check stability across seeds, use a new stage name such as pilot-seed7.
"""

import argparse
import hashlib
import json
import os
import resource
import time
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles import topic_metrics as tm
from signed_roles.builders.edge_topics import (
    CHUNK,
    MODEL,
    REVISION,
    cluster,
    corpus,
    device_name,
    embed,
    export,
    fingerprint,
    reduce,
    training_indices,
    vectorizer,
)

OUT = Path("results/edge_topics")
WORK = OUT / "work"
RUNS = OUT / "runs"
CONFIGS = {
    "A": ("visible", "eom"),
    "B": ("masked", "eom"),
    "C": ("visible", "leaf"),
    "D": ("masked", "leaf"),
}
PARTNER = {"A": "B", "C": "D"}


def rss_gb():
    for line in Path("/proc/self/status").read_text().splitlines():
        if line.startswith("VmRSS"):
            return int(line.split()[1]) / 1e6
    return np.nan


def peak_gb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6


def log(message):
    print(f"[{time.strftime('%H:%M:%S')}] {message} (RSS {rss_gb():.1f} GB)", flush=True)


def check_stage(stage, settings):
    """A stage names one sample and fit. Refuse to reuse its caches and runs with others."""
    path = WORK / stage / "stage.json"
    if path.exists():
        stored = json.loads(path.read_text())
    else:
        # Stages run before this check: recover the settings from finished runs.
        stored = next(
            (
                {k: m[k] for k in settings}
                for m in map(json.loads, map(Path.read_text, sorted(RUNS.glob("*/metrics.json"))))
                if m.get("stage") == stage
            ),
            None,
        )
        if stored is None and (path.parent / "documents.parquet").exists():
            raise SystemExit(
                f"Stage {stage} has caches with unrecorded settings. Choose another --stage."
            )
    # Older stage files lack the device.
    if stored is not None and {**settings, **stored} != settings:
        raise SystemExit(
            f"Stage {stage} was run with {stored}, not {settings}. Choose another --stage."
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings))


def prepare(stage, limit):
    """Documents with visible and masked text, and the edge mapping, cached per stage."""
    from scripts.cluster_edges import chile, mask_roster

    folder = WORK / stage
    docs_path, map_path = folder / "documents.parquet", folder / "mapping.parquet"
    if docs_path.exists() and map_path.exists():
        return pd.read_parquet(docs_path), pd.read_parquet(map_path)
    folder.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    data = chile()
    data["period"] = data.period.astype("string")
    docs, mapping = corpus(data, limit, seed=42)
    del data
    docs["masked"] = mask_roster(docs.text)
    docs.to_parquet(docs_path, index=False)
    mapping.to_parquet(map_path, index=False)
    log(
        f"{stage}: {len(docs)} documents, {len(mapping)} edges in {time.monotonic() - started:.0f}s"
    )
    return docs, mapping


def text_of(docs, variant):
    return docs.masked if variant == "masked" else docs.text


def embeddings(docs, stage, variant, device, batch):
    """E5 vectors with the cached chunks of edge_topics.embed, plus timing and GPU memory."""
    import torch

    texts = text_of(docs, variant).tolist()
    key = fingerprint(texts, device)
    chunks = -(-len(texts) // CHUNK)
    cached = sum(
        (OUT / "cache" / key / f"{s:08d}.npy").exists() for s in range(0, len(texts), CHUNK)
    )
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    started = time.monotonic()
    matrix, key = embed(texts, OUT / "cache", device, batch)
    seconds = time.monotonic() - started
    stats_path = WORK / stage / f"embedding-{variant}.json"
    if cached < chunks:
        stats = {
            "variant": variant,
            "documents": len(texts),
            "chunks_computed": chunks - cached,
            "seconds": seconds,
            "texts_per_second": (chunks - cached) * CHUNK / seconds if seconds else np.nan,
            "gpu_peak_gb": torch.cuda.max_memory_allocated() / 1e9 if device == "cuda" else 0.0,
            "gpu": torch.cuda.get_device_name(0) if device == "cuda" else device,
            "batch": batch,
            "key": key,
        }
        if not stats_path.exists() or cached == 0:
            stats_path.write_text(json.dumps(stats, indent=2))
    log(f"embeddings {variant}: {len(texts)} in {seconds:.0f}s ({cached}/{chunks} chunks cached)")
    return matrix, key


def projection(matrix, key, train, seed, stage, variant):
    digest = hashlib.sha256(np.sort(train).tobytes()).hexdigest()[:12]
    path = WORK / stage / f"umap-{variant}-{key[:12]}-{digest}-seed{seed}.npy"
    if path.exists():
        return np.load(path)
    started = time.monotonic()
    reduced = reduce(matrix, train, seed)
    np.save(path, reduced)
    seconds = time.monotonic() - started
    (WORK / stage / f"umap-{variant}.json").write_text(
        json.dumps({"seconds": seconds, "train": len(train), "documents": len(matrix)})
    )
    log(f"UMAP {variant}: fit {len(train)}, projected {len(matrix)} in {seconds:.0f}s")
    return reduced


def evaluate(result, mapping, words, matrix, binary, vocabulary, names, periods, temporal_min):
    """Run-level metrics and one row per topic."""
    labels = result.topic.to_numpy()
    edges = mapping.merge(result[["doc", "topic"]], on="doc", validate="m:1")
    sizes = tm.size_stats(labels)
    coherence = tm.npmi(words, binary, vocabulary)
    inner, between = tm.cohesion(matrix, labels)
    time_table = tm.temporal(result, periods, temporal_min).set_index("topic")
    actors = tm.actor_profile(edges).set_index("topic")
    counts = (
        result[result.topic >= 0]
        .groupby("topic")
        .agg(
            documents=("doc", "size"),
            training=("fit", "sum"),
            first_period=("period", "min"),
            last_period=("period", "max"),
        )
    )
    rows = []
    for topic, row in counts.iterrows():
        profile = tm.term_profile(words[topic], names)
        share = actors.loc[topic, "top_actor_share"]
        rows.append(
            {
                "topic": topic,
                **row.to_dict(),
                **actors.loc[topic].to_dict(),
                **time_table.loc[topic].to_dict(),
                "npmi": coherence[topic],
                "cohesion": inner[topic],
                **profile,
                "category": tm.classify(profile, share),
                "words": " · ".join(words[topic]),
            }
        )
    topics = pd.DataFrame(rows)
    overlap = tm.actor_overlap(edges)
    assigned = topics.documents.sum() if len(topics) else 0
    by_category = topics.groupby("category").documents.sum() / assigned if assigned else {}
    weights = topics.documents / assigned if assigned else None
    metrics = {
        **sizes,
        "edges": len(edges),
        "unassigned_edges": float(edges.topic.lt(0).mean()),
        "npmi_mean": float(topics.npmi.mean()),
        "npmi_weighted": float((topics.npmi.fillna(-1) * weights).sum()) if assigned else np.nan,
        "diversity": tm.diversity(words),
        "cohesion_weighted": float((topics.cohesion * weights).sum()) if assigned else np.nan,
        "centroid_similarity": between,
        "periods_total": len(periods),
        "periods_present_median": float(topics.periods_present.median()),
        "topics_all_periods_75": float((topics.periods_present >= 0.75 * len(periods)).mean()),
        "peak_period_share_median": float(topics.peak_period_share.median()),
        "actors_median": float(topics.actors.median()),
        "pairs_median": float(topics.pairs.median()),
        "top_actor_share_median": float(topics.top_actor_share.median()),
        "actor_jaccard_mean": float(overlap.jaccard.mean()) if len(overlap) else np.nan,
        "substantive_topics": int(topics.category.eq("sustantivo").sum()),
        **{f"share_{k.replace('/', '_')}": float(v) for k, v in dict(by_category).items()},
        "substantive_coverage": float(
            topics.loc[topics.category.eq("sustantivo"), "documents"].sum() / len(result)
        ),
    }
    return metrics, topics, overlap


def run(args):
    os.umask(0o077)
    device = device_name(args.device)
    log(f"Embeddings on {device}. UMAP and HDBSCAN on CPU.")
    settings = {"limit": args.limit, "fit_size": args.fit_size, "seed": args.seed}
    check_stage(args.stage, {**settings, "device": device})
    docs, mapping = prepare(args.stage, args.limit)
    train = training_indices(docs, None, args.fit_size, args.seed)
    log(f"{len(docs)} documents, {len(train)} articles to fit")
    from scripts.cluster_edges import roster_names

    names = roster_names()
    periods = sorted(docs.period.unique())
    temporal_min = 1 if len(docs) < 50000 else 5
    variants = sorted({CONFIGS[c][0] for c in args.configs})
    for variant in variants:
        matrix, key = embeddings(docs, args.stage, variant, device, args.batch)
        reduced = projection(matrix, key, train, args.seed, args.stage, variant)
        frame = docs[["doc", "article_id", "period"]].assign(text=text_of(docs, variant))
        reference = vectorizer(max_features=None, binary=True)
        binary = reference.fit_transform(frame.text).tocsc()
        vocabulary = reference.vocabulary_
        for config in args.configs:
            if CONFIGS[config][0] != variant:
                continue
            selection = CONFIGS[config][1]
            for minimum in args.minimum:
                name = f"{args.stage}-{config}-{variant}-{selection}-min{minimum}"
                folder = RUNS / name
                if (folder / "metrics.json").exists():
                    log(f"{name}: done, skipped")
                    continue
                log(f"{name}: clustering")
                started = time.monotonic()
                result, words = cluster(frame, reduced, train, minimum, selection, top=10)
                seconds = time.monotonic() - started
                terms = {i: " · ".join(w[:8]) for i, w in words.items()}
                metadata = {
                    "stage": args.stage,
                    "config": config,
                    "variant": variant,
                    "selection": selection,
                    "minimum": minimum,
                    "seed": args.seed,
                    "limit": args.limit,
                    "fit_size": args.fit_size,
                    "model": MODEL,
                    "revision": REVISION,
                    "device": device,
                    "cache": key,
                    "training": len(train),
                    "versions": {
                        k: version(k)
                        for k in (
                            "torch",
                            "bertopic",
                            "sentence-transformers",
                            "umap-learn",
                            "hdbscan",
                            "scikit-learn",
                        )
                    },
                }
                export(folder, result, mapping, terms, dict(metadata))
                metrics, topics, overlap = evaluate(
                    result, mapping, words, matrix, binary, vocabulary, names, periods, temporal_min
                )
                topics.to_csv(folder / "topic_metrics.csv", index=False, encoding="utf-8-sig")
                overlap.to_csv(folder / "actor_overlap.csv", index=False)
                result[result.topic >= 0].groupby("topic").sample(
                    n=5, replace=True, random_state=args.seed
                ).drop_duplicates("doc")[["topic", "period", "text"]].to_csv(
                    folder / "examples_random.csv", index=False, encoding="utf-8-sig"
                )
                metrics.update(
                    metadata,
                    name=name,
                    documents=len(result),
                    cluster_seconds=seconds,
                    peak_rss_gb=peak_gb(),
                )
                (folder / "metrics.json").write_text(json.dumps(metrics, indent=2, default=str))
                log(
                    f"{name}: {metrics['clusters']} topics, {metrics['unassigned']:.1%} unassigned, "
                    f"{metrics.get('share_sustantivo', 0):.1%} of assigned docs substantive, "
                    f"{seconds:.0f}s"
                )
        del matrix, reduced, binary


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    go = sub.add_parser("run")
    go.add_argument("--stage", required=True, help="pilot or full; names the cache and runs")
    go.add_argument("--limit", type=int, default=5000, help="documents, 0 for all")
    go.add_argument("--fit-size", type=int, default=30000)
    go.add_argument("--configs", nargs="+", choices=sorted(CONFIGS), default=sorted(CONFIGS))
    go.add_argument("--minimum", type=int, nargs="+", default=[20, 50])
    go.add_argument("--batch", type=int, default=32)
    go.add_argument("--device", choices=["auto", "cuda", "cpu"], default="cuda")
    go.add_argument("--seed", type=int, default=42)
    sub.add_parser("report")
    args = parser.parse_args()
    if args.command == "run":
        run(args)
    else:
        from scripts.edge_topic_report import report

        report(OUT, RUNS, WORK, CONFIGS, PARTNER)


if __name__ == "__main__":
    main()

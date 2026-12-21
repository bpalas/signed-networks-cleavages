"""Local multilingual embeddings and open topic discovery for edge evidence."""

import hashlib
import json
import os
import time
from tempfile import NamedTemporaryFile

import numpy as np

MODEL = "intfloat/multilingual-e5-small"
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
CHUNK = 1024


def corpus(edges, limit, seed):
    """One document per distinct text per article, preserving the input row mapping."""
    required = ["article_id", "period", "text"]
    if edges[required].isna().any().any() or edges.article_id.astype(str).str.strip().eq("").any():
        raise ValueError("Missing article_id, period or text")
    if edges.groupby("article_id").period.nunique().max() != 1:
        raise ValueError("An article crosses periods")
    edges = edges.copy()
    # A list of tokens per row materializes tens of millions of strings on Chile v5.
    edges["text"] = edges.text.map(lambda value: " ".join(value.split()))
    if edges.text.eq("").any() or edges.edge_row.duplicated().any():
        raise ValueError("Empty text or repeated edge_row")
    documents = edges[required].drop_duplicates()
    if limit and limit < len(documents):
        documents = documents.sample(n=limit, random_state=seed)
    documents = documents.reset_index(drop=True).rename_axis("doc").reset_index()
    mapping = edges.merge(documents, on=required, validate="m:1").drop(columns="text")
    return documents, mapping


def training_indices(docs, cutoff, fit_size, seed):
    eligible = docs if not cutoff else docs[docs.period < cutoff]
    # One vote per article for fitting. Transform the remaining excerpts afterwards.
    ids = eligible.sample(frac=1, random_state=seed).drop_duplicates("article_id").doc
    return ids.iloc[:fit_size].to_numpy()


def fingerprint(texts, device):
    h = hashlib.sha256()
    h.update(f"{MODEL}:{REVISION}:{device}:256:query:".encode())
    for text in texts:
        data = text.encode()
        h.update(len(data).to_bytes(8, "little"))
        h.update(data)
    return h.hexdigest()


def device_name(requested):
    import torch

    if requested == "auto":
        if torch.cuda.is_available():
            return "cuda"
        return "mps" if torch.backends.mps.is_available() else "cpu"
    if requested == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable. Check the GPU driver and PyTorch build.")
    if requested == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable")
    return requested


def embed(texts, cache, device, batch):
    """Commit each chunk atomically. A different input or precision gets a new key."""
    import torch
    from sentence_transformers import SentenceTransformer

    key = fingerprint(texts, device)
    folder = cache / key
    folder.mkdir(parents=True, exist_ok=True)
    matrix = np.empty((len(texts), 384), dtype="float32")
    model = None
    started = time.monotonic()
    processed = 0
    for start in range(0, len(texts), CHUNK):
        end = min(start + CHUNK, len(texts))
        path = folder / f"{start:08d}.npy"
        if path.exists():
            matrix[start:end] = np.load(path, allow_pickle=False)
            continue
        if model is None:
            from huggingface_hub import snapshot_download

            model_path = snapshot_download(
                MODEL,
                revision=REVISION,
                token=False,
                allow_patterns=["*.json", "model.safetensors", "sentencepiece.bpe.model"],
            )
            model = SentenceTransformer(model_path, device=device, local_files_only=True)
            model.max_seq_length = 256
            if device == "cuda":
                model.half()
            started = time.monotonic()
        samples = ["query: " + s for s in texts[start:end]]
        while True:
            try:
                output = model.encode(
                    samples,
                    batch_size=batch,
                    show_progress_bar=False,
                    normalize_embeddings=True,
                    convert_to_numpy=True,
                )
                break
            except torch.cuda.OutOfMemoryError:
                if device != "cuda" or batch <= 1:
                    raise
                batch = max(1, batch // 2)
                print(f"CUDA memory limit, retrying with batch {batch}", flush=True)
            torch.cuda.empty_cache()
        if not np.isfinite(output).all():
            raise ValueError("Non-finite embeddings")
        matrix[start:end] = output
        with NamedTemporaryFile(dir=folder, delete=False) as tmp:
            np.save(tmp, matrix[start:end], allow_pickle=False)
        os.replace(tmp.name, path)
        processed += end - start
        speed = processed / (time.monotonic() - started)
        print(
            f"{device} {end}/{len(texts)}, {speed:.1f} texts/s, {(len(texts) - end) / speed / 60:.1f} min remaining",
            flush=True,
        )
    return matrix, key


STOPWORDS = (
    "para como entre sobre tras desde hasta contra ante este esta estos estas otros otras "
    "todo toda todos todas porque pero sino cuando donde tiene tienen hace hizo mismo misma parte "
    "sido puede quien quienes dijo luego ayer solo tambien sera estan mientras ademas asi segun "
    "aseguro senalo explico respecto tanto despues con una por del que los las mas sus fue sin "
    "han esa eso hay ser son nos muy era dos uno ese hoy anos persona"
)
STOP = STOPWORDS.split()


def vectorizer(max_features=30000, binary=False):
    from sklearn.feature_extraction.text import CountVectorizer

    return CountVectorizer(
        strip_accents="unicode",
        stop_words=STOP,
        token_pattern=r"(?u)\b[a-z]{3,}\b",
        max_features=max_features,
        binary=binary,
    )


def reducer(seed):
    from umap import UMAP

    return UMAP(
        n_neighbors=15,
        n_components=5,
        metric="cosine",
        min_dist=0.0,
        random_state=seed,
        transform_seed=seed,
        n_jobs=1,
        low_memory=True,
    )


def reduce(matrix, train, seed):
    """Fit UMAP on the training documents and project every document.

    UMAP does not depend on the HDBSCAN settings, so one projection serves every
    min_cluster_size and selection method for the same embeddings, sample and seed.
    """
    model = reducer(seed)
    reduced = np.empty((len(matrix), 5), dtype="float32")
    fitted = np.zeros(len(matrix), dtype=bool)
    fitted[train] = True
    reduced[train] = model.fit_transform(matrix[train])
    rest = np.flatnonzero(~fitted)
    for start in range(0, len(rest), 4096):
        ids = rest[start : start + 4096]
        reduced[ids] = model.transform(matrix[ids])
    return reduced


def cluster(docs, reduced, train, minimum, selection="eom", top=8):
    """HDBSCAN and c-TF-IDF terms on a UMAP projection from reduce()."""
    from bertopic import BERTopic
    from bertopic.dimensionality import BaseDimensionalityReduction
    from hdbscan import HDBSCAN

    clusterer = HDBSCAN(
        min_cluster_size=minimum,
        cluster_selection_method=selection,
        min_samples=10,
        metric="euclidean",
        prediction_data=True,
        core_dist_n_jobs=1,
    )
    model = BERTopic(
        language="multilingual",
        embedding_model=None,
        umap_model=BaseDimensionalityReduction(),
        hdbscan_model=clusterer,
        vectorizer_model=vectorizer(),
        calculate_probabilities=False,
        verbose=False,
    )
    labels = np.full(len(docs), -1, dtype=int)
    strengths = np.zeros(len(docs))
    fitted = np.zeros(len(docs), dtype=bool)
    fitted[train] = True
    labels[train], strengths[train] = model.fit_transform(
        docs.text.iloc[train].tolist(), reduced[train]
    )
    if (labels[train] < 0).all():
        raise ValueError(
            "All training documents are outliers. Increase the pilot size or lower --minimum."
        )
    rest = np.flatnonzero(~fitted)
    for start in range(0, len(rest), 4096):
        ids = rest[start : start + 4096]
        labels[ids], strengths[ids] = model.transform(docs.text.iloc[ids].tolist(), reduced[ids])
    assignments = docs.assign(topic=labels, strength=strengths, fit=fitted)
    words = {i: [w for w, _ in model.get_topic(i)[:top] if w] for i in np.unique(labels) if i >= 0}
    return assignments, words


def discover(docs, matrix, train, minimum, seed, selection="eom"):
    reduced = reduce(matrix, train, seed)
    assignments, words = cluster(docs, reduced, train, minimum, selection)
    return assignments, {i: " · ".join(w) for i, w in words.items()}


def export(folder, docs, mapping, terms, metadata):
    folder.mkdir(parents=True, exist_ok=True)
    docs = docs.assign(fit_article=docs.article_id.isin(docs.loc[docs.fit, "article_id"]))
    docs.drop(columns="text").to_parquet(folder / "documents.parquet", index=False)
    edges = mapping.merge(
        docs[["doc", "topic", "strength", "fit", "fit_article"]], on="doc", validate="m:1"
    )
    edges.sort_values("edge_row").to_parquet(folder / "edge_topics.parquet", index=False)
    summary = (
        docs.groupby("topic")
        .agg(
            documents=("doc", "size"),
            articles=("article_id", "nunique"),
            periods=("period", "nunique"),
            training=("fit", "sum"),
        )
        .reset_index()
    )
    summary["terms"] = summary.topic.map(terms).fillna("sin asignar")
    summary.to_csv(folder / "topics.csv", index=False, encoding="utf-8-sig")
    docs.groupby(["period", "topic"]).size().rename("documents").to_csv(folder / "periods.csv")
    examples = (
        docs[docs.fit & docs.topic.ge(0)]
        .sort_values("strength", ascending=False)
        .groupby("topic")
        .head(5)
        .sort_values("topic")
    )
    examples.to_parquet(folder / "examples.parquet", index=False)
    overview = examples[["topic", "period", "strength", "text"]].copy()
    overview["text"] = overview.text.map(
        lambda s: "'" + s if s.startswith(("=", "+", "-", "@")) else s
    )
    overview["label"] = ""
    overview.to_csv(folder / "review.csv", index=False, encoding="utf-8-sig")
    metadata.update(
        documents=len(docs),
        articles=docs.article_id.nunique(),
        edges=len(edges),
        clusters=len(terms),
        unassigned=float(docs.topic.eq(-1).mean()),
    )
    (folder / "run.json").write_text(json.dumps(metadata, indent=2, default=str), encoding="utf8")
    print(f"{len(terms)} topics, {metadata['unassigned']:.1%} unassigned. {folder}", flush=True)

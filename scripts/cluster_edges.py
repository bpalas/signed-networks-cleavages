"""Discover open topics from Chile v5 or a user-supplied edge corpus."""

import argparse
import os
import re
import unicodedata
from importlib.metadata import version
from itertools import product
from pathlib import Path
from tempfile import mkdtemp

import numpy as np
import pandas as pd
from signed_roles.builders.edge_topics import (
    MODEL,
    REVISION,
    cluster,
    corpus,
    device_name,
    embed,
    export,
    reduce,
    training_indices,
)


def chile():
    from scripts.chile_topics import normalize, read
    from scripts.chile_v5 import ROOT
    from scripts.fetch_chile_v5 import download

    files = ("edges.parquet", "articles_text_v5.parquet")
    if not os.environ.get("HF_TOKEN") and any(not (ROOT / f).exists() for f in files):
        raise SystemExit("Set HF_TOKEN for private Chile v5 or pass --input corpus.parquet")
    download()
    fields = ["article_id", "period", "from_aid", "to_aid", "evidence_quote"]
    source = pd.read_parquet(ROOT / "edges.parquet", columns=fields + ["from_type", "to_type"])
    keep = (
        (source.from_type == "roster_actor")
        & (source.to_type == "roster_actor")
        & (source.period < "2026")
    )
    frame = source.loc[keep, fields].copy()
    frame["edge_row"] = np.flatnonzero(keep)
    frame["evidence_quote"] = frame.evidence_quote.map(normalize)
    keys = ["article_id", "evidence_quote"]
    spans = read()[keys + ["context"]].drop_duplicates()
    data = frame.merge(spans, on=keys, how="left", validate="m:1")
    if data.context.isna().any():
        raise ValueError(
            "Context cache differs from source. Rebuild data/interim/chile_context.parquet"
        )
    data = data[data.context.ne("")].copy()
    data["text"] = data.evidence_quote + " | " + data.context
    return data.drop(columns=["context", "evidence_quote"])


def roster_names():
    """Folded name and surname tokens of every Chile v5 roster actor."""
    from scripts.chile_v5 import ROOT

    names = set()
    for prefix in ("from", "to"):
        key = prefix + "_name"
        column = pd.read_parquet(
            ROOT / "edges.parquet", columns=[key], filters=[(prefix + "_type", "=", "roster_actor")]
        )[key]
        for name in column.dropna().unique():
            names.update(fold(word) for word in name.split() if len(word) >= 3)
    names.difference_update({"las", "los", "del", "san", "de", "van", "una", "con", "por"})
    return names


def fold(word):
    return unicodedata.normalize("NFD", word.lower()).encode("ascii", "ignore").decode()


def mask_roster(texts):
    """A sensitivity check for names, including mentions outside the two endpoints."""
    names = roster_names()

    def replace(match):
        word = match.group()
        return "persona" if fold(word) in names else word

    capitalized = re.compile(r"\b[A-ZÁÉÍÓÚÜÑ][a-zA-ZáéíóúüñÁÉÍÓÚÜÑ]{2,}\b")
    return texts.map(lambda text: capitalized.sub(replace, text))


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, help="Parquet with article_id, period and text. Default Chile v5."
    )
    parser.add_argument("--device", choices=["auto", "cuda", "mps", "cpu"], default="auto")
    parser.add_argument(
        "--limit", type=int, default=5000, help="Sample size in documents, 0 for all"
    )
    parser.add_argument(
        "--mask-names", action="store_true", help="Mask capitalized Chile roster names"
    )
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--fit-size", type=int, default=30000)
    parser.add_argument(
        "--before", help="Fit using periods strictly before this lexicographic boundary"
    )
    parser.add_argument("--minimum", type=int, nargs="+", default=[30])
    parser.add_argument("--selection", choices=["eom", "leaf"], nargs="+", default=["eom"])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.limit < 0 or args.batch < 1 or min(args.minimum) < 2 or args.fit_size < 50:
        parser.error("Invalid size, batch or minimum")
    device = device_name(args.device)
    print(f"Embeddings on {device}. UMAP and HDBSCAN on CPU.", flush=True)
    if args.input and args.mask_names:
        parser.error("--mask-names requires the Chile v5 roster")
    if args.input:
        data = pd.read_parquet(args.input, columns=["article_id", "period", "text"])
        data["edge_row"] = np.arange(len(data))
    else:
        data = chile()
    data["period"] = data.period.astype("string")
    docs, mapping = corpus(data, args.limit, seed=42)
    del data
    if args.mask_names:
        docs["text"] = mask_roster(docs.text)
    train = training_indices(docs, args.before, args.fit_size, args.seed)
    if len(train) < max(50, 2 * max(args.minimum)):
        parser.error(f"Only {len(train)} eligible articles for fitting")
    root = Path("results/edge_topics")
    print(f"{len(docs)} documents, {len(train)} articles to fit.", flush=True)
    matrix, key = embed(docs.text.tolist(), root / "cache", device, args.batch)
    # UMAP does not depend on the HDBSCAN settings. One projection serves every run.
    reduced = reduce(matrix, train, args.seed)
    for selection, minimum in product(args.selection, args.minimum):
        print(f"Fitting BERTopic, {selection}, min_cluster_size={minimum}", flush=True)
        result, words = cluster(docs, reduced, train, minimum, selection)
        terms = {i: " · ".join(w) for i, w in words.items()}
        folder = Path(
            mkdtemp(dir=root, prefix=f"{key[:12]}-{selection}-seed{args.seed}-min{minimum}-")
        )
        metadata = {
            **vars(args),
            "minimum": minimum,
            "selection": selection,
            "model": MODEL,
            "revision": REVISION,
            "device": device,
            "cache": key,
            "training": len(train),
            "versions": {
                k: version(k)
                for k in ("torch", "bertopic", "sentence-transformers", "umap-learn", "hdbscan")
            },
        }
        export(folder, result, mapping, terms, metadata)


if __name__ == "__main__":
    main()

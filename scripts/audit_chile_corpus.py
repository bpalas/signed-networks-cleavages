"""Audit Chile v5: version, duplicates, excerpt-to-edge matches and yearly coverage.

Texts are read locally. Only aggregate counts are written.

    python -m scripts.audit_chile_corpus
"""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from scripts.chile_topics import CACHE, locate, normalize
from scripts.chile_v5 import HASHES, ROOT, labels, verify
from scripts.cluster_edges import fold

FIELDS = [
    "article_id",
    "period",
    "from_aid",
    "to_aid",
    "from_type",
    "to_type",
    "from_name",
    "to_name",
    "polarity",
    "sign",
    "act_type",
    "evidence_quote",
    "quote_verbatim",
]


def occurrences(body, quote):
    """0 absent, 1 unique, 2 repeated, -1 empty quote. Overlaps count as repeats."""
    if not quote:
        return -1
    first = body.find(quote)
    if first < 0:
        return 0
    return 1 if body.find(quote, first + 1) < 0 else 2


def named(text, name):
    """Whether any name token of three letters or more appears as a word."""
    words = set(fold(text).replace(".", " ").replace(",", " ").split())
    return any(len(w) >= 3 and w in words for w in fold(name or "").split())


def scan(quotes):
    """One pass over the articles, in batches, to locate quotes and fingerprint bodies."""
    spans, articles = [], []
    source = pq.ParquetFile(ROOT / "articles_text_v5.parquet")
    columns = ["article_id", "publish_date", "period", "title", "body"]
    for batch in source.iter_batches(batch_size=4096, columns=columns):
        for article, date, period, title, body in zip(
            *[c.to_pylist() for c in batch.columns], strict=True
        ):
            full = normalize(body)
            digest = hashlib.blake2b(full.lower().encode(), digest_size=12).hexdigest()
            articles.append((article, date, period, title, digest if full else ""))
            for quote in quotes.get(article, ()):
                spans.append((article, quote, occurrences(full, quote), locate(full, quote)))
    return (
        pd.DataFrame(spans, columns=["article_id", "evidence_quote", "found", "context"]),
        pd.DataFrame(articles, columns=["article_id", "date", "period", "title", "body"]),
    )


def duplicates(edges, articles):
    """Repeated records and republished bodies, including those crossing study partitions."""
    copies = articles[articles.body.ne("") & articles.body.duplicated(keep=False)].copy()
    copies["layer"] = labels(copies.title)
    copies["block"] = (copies.period.str[:4].astype(int) - 2014) // 4
    held = copies[copies.period.lt("2026") & copies.layer.ne("exclude")]
    layers = held.groupby("body").layer.agg(["nunique", lambda s: s.eq("train").any()])
    content = ["article_id", "from_aid", "to_aid", "sign", "act_type", "evidence_quote"]
    return {
        "edge_records": len(edges),
        "identical_edge_records": int(edges.duplicated().sum()),
        "repeated_relation_same_quote": int(edges.duplicated(content).sum()),
        "articles": len(articles),
        "repeated_article_id": int(articles.article_id.duplicated().sum()),
        "empty_body": int(articles.body.eq("").sum()),
        "articles_sharing_a_body": len(copies),
        "surplus_copies": len(copies) - copies.body.nunique(),
        "bodies_crossing_blocks": int(copies.groupby("body").block.nunique().gt(1).sum()),
        "bodies_crossing_train_and_held": int((layers.iloc[:, 0].gt(1) & layers.iloc[:, 1]).sum()),
        "articles_in_bodies_crossing_train_and_held": int(
            held.body.isin(layers.index[layers.iloc[:, 0].gt(1) & layers.iloc[:, 1]]).sum()
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("docs/research"))
    out = parser.parse_args().out
    for name in HASHES:
        verify(ROOT / name)
    edges = pd.read_parquet(ROOT / "edges.parquet", columns=FIELDS)
    roster = edges.from_type.eq("roster_actor") & edges.to_type.eq("roster_actor")
    study = roster & edges.period.lt("2026")
    part = edges[study].copy()
    part["evidence_quote"] = part.evidence_quote.map(normalize)
    spans, articles = scan(part.groupby("article_id").evidence_quote.unique().to_dict())
    rows = [("version", k, v) for k, v in {"files_matching_sha256": len(HASHES)}.items()]
    rows += [("duplicates", k, v) for k, v in duplicates(edges, articles).items()]

    keyed = edges[["article_id", "period"]].drop_duplicates()
    joined = keyed.merge(articles[["article_id", "period"]], on="article_id", how="left")
    half = pd.to_datetime(articles.date)
    expected = half.dt.year.astype(str) + "H" + ((half.dt.month > 6) + 1).astype(str)
    rows += [
        ("keys", "edge_articles_without_text", int(joined.period_y.isna().sum())),
        ("keys", "edge_article_period_mismatch", int((joined.period_x != joined.period_y).sum())),
        (
            "keys",
            "articles_without_edges",
            int((~articles.article_id.isin(keyed.article_id)).sum()),
        ),
        ("keys", "date_outside_period", int((expected != articles.period).sum())),
        (
            "keys",
            "roster_edge_without_id",
            int(part[["from_aid", "to_aid"]].isna().any(axis=1).sum()),
        ),
        ("keys", "self_relations", int(part.from_aid.eq(part.to_aid).sum())),
    ]
    for (polarity, sign), n in edges.groupby(["polarity", "sign"], dropna=False).size().items():
        rows.append(("sign", f"{polarity}:{sign:+d}", n))

    data = part.merge(spans, on=["article_id", "evidence_quote"], validate="m:1", how="left")
    names = {1: "unique", 0: "absent", 2: "repeated", -1: "empty"}
    for code, name in names.items():
        for verbatim in (True, False):
            n = (data.found.eq(code) & data.quote_verbatim.eq(verbatim)).sum()
            rows.append(("excerpt", f"{name}:{'verbatim' if verbatim else 'not_verbatim'}", int(n)))
    rows.append(("excerpt", "unmatched_rows", int(data.found.isna().sum())))
    cache = pd.read_parquet(CACHE, columns=["article_id", "evidence_quote", "context"])
    cache = cache.drop_duplicates()
    check = spans.merge(cache, on=["article_id", "evidence_quote"], how="outer", indicator=True)
    stale = check._merge.ne("both") | check.context_x.ne(check.context_y)
    rows.append(("excerpt", "context_cache_differences", int(stale.sum())))

    located = data[data.context.ne("")].copy()
    documents = located.drop_duplicates(["article_id", "period", "evidence_quote", "context"])
    rows += [
        ("excerpt", "edges_with_document", len(located)),
        ("excerpt", "documents", len(documents)),
        ("excerpt", "articles_with_document", documents.article_id.nunique()),
    ]
    sample = located.sample(min(20000, len(located)), random_state=42)
    for where in ("quote", "window"):
        text = (
            sample.evidence_quote
            if where == "quote"
            else (sample.evidence_quote + " " + sample.context)
        )
        hits = np.array(
            [
                [named(t, a), named(t, b)]
                for t, a, b in zip(text, sample.from_name, sample.to_name, strict=True)
            ]
        )
        rows.append(("names_sampled", f"{where}_has_both", float(hits.all(axis=1).mean())))
        rows.append(("names_sampled", f"{where}_has_neither", float((~hits).all(axis=1).mean())))

    for frame in (edges, data, documents, articles):
        frame["year"] = frame.period.str[:4].astype(int)
    signed = data[data.sign.ne(0)]
    coverage = pd.DataFrame(
        {
            "articles": articles.groupby("year").size(),
            "edges": edges.groupby("year").size(),
            "roster_edges": data.groupby("year").size(),
            "signed": signed.groupby("year").size(),
            "positive_share": signed.sign.gt(0).groupby(signed.year).mean(),
            "located_edges": data[data.context.ne("")].groupby("year").size(),
            "documents": documents.groupby("year").size(),
        }
    )
    coverage["located_share"] = coverage.located_edges / coverage.roster_edges
    counts = coverage.columns.drop(["positive_share", "located_share"])
    coverage[counts] = coverage[counts].astype("Int64")
    coverage.rename_axis("year").to_csv(out / "chile-corpus-years.csv", float_format="%.4f")
    text = [(c, k, f"{v:.4f}" if isinstance(v, float) else str(v)) for c, k, v in rows]
    table = pd.DataFrame(text, columns=["check", "item", "value"])
    table.to_csv(out / "chile-corpus-audit.csv", index=False)


if __name__ == "__main__":
    main()

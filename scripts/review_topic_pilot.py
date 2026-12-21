"""Sample private, blinded excerpts for semantic review of a Chile topic run."""

import argparse
import csv
import os
from pathlib import Path

import pandas as pd

from scripts.chile_topics import normalize, read
from scripts.chile_v5 import ROOT


def sample(edges):
    # Draw at article level to avoid repeated coverage within and across groups.
    pool = edges.drop_duplicates("doc").sample(frac=1, random_state=441)
    used = set()
    pieces = []
    for topic, group in pool.groupby("topic", sort=True):
        n = 12 if topic == -1 else 8
        cases = group[~group.article_id.isin(used)].drop_duplicates("article_id").head(n)
        used.update(cases.article_id)
        pieces.append(cases)
    cases = pd.concat(pieces).sample(frac=1, random_state=644).reset_index(drop=True)
    return cases.assign(case=cases.index + 1)


def original_text(cases):
    raw = pd.read_parquet(ROOT / "edges.parquet", columns=["article_id", "evidence_quote"])
    quotes = raw.iloc[cases.edge_row].reset_index(drop=True)
    if not cases.article_id.equals(quotes.article_id):
        raise ValueError("Source row mismatch")
    quotes["evidence_quote"] = quotes.evidence_quote.map(normalize)
    cache = read()
    context = cache.loc[
        cache.article_id.isin(quotes.article_id),
        ["article_id", "evidence_quote", "context"],
    ].drop_duplicates()
    excerpts = quotes.merge(
        context, on=["article_id", "evidence_quote"], validate="m:1", how="left"
    )
    if excerpts.context.isna().any():
        raise ValueError("Missing source context")
    return excerpts[["evidence_quote", "context"]]


def write(folder, cases, excerpts):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    blind = excerpts.rename(columns={"evidence_quote": "extracto", "context": "entorno"}).copy()
    for col in blind:
        blind[col] = blind[col].map(
            lambda text: "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text
        )
    blind.insert(0, "caso", cases.case)
    for field in ("asunto", "tipo", "confianza"):
        blind[field] = ""
    key = cases[["case", "topic", "doc", "article_id", "period"]]
    for name, table in (("lector_A", blind), ("lector_B", blind), ("clave", key)):
        table.to_csv(
            folder / f"{name}.csv", index=False, encoding="utf-8-sig", quoting=csv.QUOTE_ALL
        )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cases = sample(pd.read_parquet(args.run / "edge_topics.parquet"))
    write(args.output, cases, original_text(cases))
    print(cases.groupby("topic").size().to_string())

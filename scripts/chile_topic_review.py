"""Generate blind local rating forms for internal reviewers, with a separate key."""

import csv
import os
from pathlib import Path

import pandas as pd

from scripts.chile_topics import PATTERNS, assign, read


def sample_cases(marked):
    # One observation per article. Keep the companion labels hidden from readers.
    pool = (
        marked[marked.period >= "2022"]
        .sample(frac=1, random_state=201)
        .drop_duplicates("article_id")
        .sample(frac=1, random_state=212)
    )
    random = pool.head(100).assign(design="random")
    extra = pool.iloc[100:]
    targeted = extra[extra.local.isin(PATTERNS)].groupby(["local", "source"]).head(10)
    cases = pd.concat([random, targeted.assign(design="targeted")])
    cases = cases.sample(frac=1, random_state=292).reset_index(drop=True)
    cases["case_id"] = cases.index + 1
    return cases


def write_forms(cases, folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = cases[["case_id", "article_id", "design", "local", "source", "headline"]]
    blind = cases[["case_id", "evidence_quote", "context", "title"]].copy()
    for col in ("evidence_quote", "context", "title"):
        blind[col] = blind[col].map(
            lambda text: "'" + text if text.startswith(("=", "+", "-", "@")) else text
        )
    blind.columns = ["caso", "extracto", "entorno", "titular"]
    blind["tema"] = ""
    blind["confianza"] = ""
    for name, frame in (("clave", key), ("lector_A", blind), ("lector_B", blind)):
        frame.to_csv(
            folder / f"{name}.csv",
            mode="x",
            index=False,
            quoting=csv.QUOTE_ALL,
            encoding="utf-8-sig",
        )


if __name__ == "__main__":
    os.umask(0o077)
    write_forms(sample_cases(assign(read())), Path("data/interim/revision_temas"))

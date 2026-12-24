"""Private blinded forms to validate the frozen policy layers with two readers.

The 100 random cases measure what the layers miss. The 30 per core layer measure
precision, as the A5 protocol asks. Excerpts read while tuning are excluded.
"""

import argparse
import csv
import json
import os
from pathlib import Path

import pandas as pd

from scripts.audit_edge_topics import find_runs
from scripts.compare_layer_sources import OUT
from scripts.policy_layers import LAYERS, VERSION, assign, fingerprint
from scripts.review_topic_pilot import original_text

CORE = ("pensiones", "seguridad", "salud", "educacion")
CHOICES = [*LAYERS, "otro", "politica", "mixto", "insuficiente"]


def draw(pool, random=100, per_layer=30, seed=311):
    """One excerpt per article and per text. Random cases first, then each core layer."""
    pool = pool.sample(frac=1, random_state=seed)
    pool = pool.drop_duplicates("article_id").drop_duplicates("text")
    pieces = [pool.head(random).assign(part="azar")]
    rest = pool.iloc[random:]
    for layer in CORE:
        cases = rest[rest.layer.eq(layer)].head(per_layer)
        if len(cases) < per_layer:
            raise ValueError(f"Only {len(cases)} excerpts for {layer}")
        pieces.append(cases.assign(part=layer))
    cases = pd.concat(pieces).sample(frac=1, random_state=seed + 1).reset_index(drop=True)
    return cases.assign(caso=cases.index + 1)


def unread():
    """Scored excerpts whose article was neither read while tuning nor in the open pilot."""
    docs = pd.read_parquet(OUT / "documents.parquet")
    scores = pd.read_parquet(OUT / "scores-v1.parquet")
    layer = pd.DataFrame({"doc": scores.doc, "layer": assign(scores)})
    pool = docs.merge(layer, on="doc", validate="1:1")
    pool = pool.merge(pd.read_parquet(OUT / "sample.parquet")[["doc", "text"]], on="doc")
    read = set(pool[pool.order < 120].article_id)
    key = pd.read_parquet(OUT / "targeted_key.parquet").doc
    read |= set(docs[docs.doc.isin(key)].article_id)
    folder, _ = find_runs(Path("results/edge_topics"), 5000)[True, "eom", 50]
    read |= set(pd.read_parquet(folder / "documents.parquet", columns=["article_id"]).article_id)
    pool = pool[~pool.article_id.isin(read)]
    first = pd.read_parquet(OUT / "edges.parquet").drop_duplicates("doc")[["doc", "edge_row"]]
    return pool.merge(first, on="doc", validate="1:1")


def write(folder, cases, excerpts):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    form = excerpts.set_axis(["extracto", "entorno"], axis=1)
    for col in form:
        form[col] = form[col].map(
            lambda t: "'" + t if t.lstrip().startswith(("=", "+", "-", "@")) else t
        )
    form.insert(0, "caso", cases.caso)
    for field in ("tema", "segundo_tema", "confianza", "nota"):
        form[field] = ""
    key = cases[["caso", "part", "layer", "doc", "article_id", "period"]]
    for name, table in (("lector_A", form), ("lector_B", form), ("clave", key)):
        table.to_csv(
            folder / f"{name}.csv", index=False, encoding="utf-8-sig", quoting=csv.QUOTE_ALL
        )
    (folder / "version.json").write_text(
        json.dumps({"version": VERSION, "fingerprint": fingerprint(), "temas": CHOICES}, indent=1)
    )


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/interim/revision_capas_v1"))
    out = parser.parse_args().output
    cases = draw(unread())
    write(out, cases, original_text(cases))
    print(cases.groupby("part").size().to_string())

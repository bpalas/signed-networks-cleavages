"""Blind readings of Chile v5: is the topic right and is the sign right?

    python -m scripts.chile_validation draw      # private forms and key, outside Git
    python -m scripts.chile_validation measure   # aggregates only

Sample A comes from the provisional headline layers of experiment 06. Sample B reuses the 220
cases drawn for the human readers of the policy taxonomy, whose own forms are never opened.
"""

import argparse
import os

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_INTERIM, DATA_RAW, ROOT

from scripts.chile_topics import normalize, read
from scripts.layer_bench import CHILE

RAW = DATA_RAW / "red-v5-chile"
HUMAN = DATA_INTERIM / "revision_capas_v1"
FOLDER = DATA_INTERIM / "validacion_chile"  # ignored by Git
KEY = DATA_INTERIM / "validacion_chile_clave"  # apart, so that a reader does not meet it
OUT = ROOT / "docs/research/experiments/07-chile-validation"
PER_SIGN = 15
NEUTRAL = 30
PART = 68  # cases per file


def plain(text):
    text = text.fillna("").str.lower().str.normalize("NFKD")
    return text.str.encode("ascii", "ignore").str.decode("ascii")


def headline(title):
    """The single layer whose words appear in the headline, or nothing."""
    text = plain(title)
    hits = pd.DataFrame({k: text.str.contains(p) for k, p in CHILE.items()})
    return hits.idxmax(axis=1).where(hits.sum(axis=1) == 1)


def confirmed(layer, text):
    """Do the words of the headline layer also appear in the quote or around it?"""
    text = plain(text)
    out = pd.Series(False, index=layer.index)
    for name, pattern in CHILE.items():
        own = layer.eq(name)
        out[own] = text[own].str.contains(pattern)
    return out


def relations():
    """Relations between listed politicians before 2026, with headline layer and context."""
    roster = [("from_type", "==", "roster_actor"), ("to_type", "==", "roster_actor")]
    use = ["article_id", "period", "from_aid", "to_aid", "from_name", "to_name", "sign"]
    e = pd.read_parquet(
        RAW / "edges.parquet",
        columns=[*use, "evidence_quote"],
        filters=[*roster, ("period", "<", "2026")],
    )
    e["quote"] = e.pop("evidence_quote").map(normalize)
    spans = read()[["article_id", "evidence_quote", "title", "context"]].drop_duplicates()
    e = e.merge(
        spans.rename(columns={"evidence_quote": "quote"}), on=["article_id", "quote"], how="left"
    )
    e = e[e.from_aid != e.to_aid].reset_index(drop=True)
    e["layer"] = headline(e.title)
    e["near"] = confirmed(e.layer, e.quote + " " + e.context.fillna(""))
    return e


def draw(e, seed=707, per_sign=PER_SIGN, neutral=NEUTRAL):
    """One relation per article and per quote, balanced by layer and sign, in random order."""
    pool = e.dropna(subset=["layer"]).sample(frac=1, random_state=seed)
    pool = pool.drop_duplicates("article_id").drop_duplicates("quote")
    parts = [
        pool[pool.layer.eq(k) & pool.sign.eq(s)].head(per_sign) for k in CHILE for s in (1, -1)
    ]
    parts.append(pool[pool.sign.eq(0)].head(neutral))
    cases = pd.concat(parts).sample(frac=1, random_state=seed + 1).reset_index(drop=True)
    if len(cases) != 2 * per_sign * len(CHILE) + neutral:
        raise ValueError("Some cell has too few relations")
    return cases.assign(caso=np.arange(1, len(cases) + 1))


def sheet(rows, name):
    """Plain text pages for a reader."""
    for n, start in enumerate(range(0, len(rows), PART), 1):
        file = FOLDER / f"{name}_{n}.txt"
        file.write_text("\n\n".join(rows[start : start + PART]) + "\n")


def forms():
    os.umask(0o077)
    FOLDER.mkdir(mode=0o700, exist_ok=False)
    KEY.mkdir(mode=0o700, exist_ok=False)
    human = pd.read_csv(HUMAN / "lector_A.csv", usecols=["caso", "extracto", "entorno"])
    used = set(pd.read_csv(HUMAN / "clave.csv", usecols=["article_id"]).article_id)
    e = relations()
    cases = draw(e[~e.article_id.isin(used)])
    keep = ["caso", "article_id", "period", "from_aid", "to_aid", "sign", "layer", "near"]
    cases[keep].to_csv(KEY / "clave_A.csv", index=False)
    a = [
        f"[{c.caso}] {c.period[:4]} · A = {c.from_name} · B = {c.to_name}\nTITULAR: {c.title}\n"
        f"CITA: {c.quote}\nENTORNO: {c.context or '(no disponible)'}"
        for c in cases.itertuples()
    ]
    b = [f"[{c.caso}] CITA: {c.extracto}\nENTORNO: {c.entorno}" for c in human.itertuples()]
    sheet(a, "A")
    sheet(b, "B")
    print(cases.groupby(["layer", "sign"]).size().unstack().to_string())
    print(cases.near.mean().round(2), sorted(p.name for p in FOLDER.iterdir()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["draw", "measure"])
    if parser.parse_args().step == "draw":
        forms()

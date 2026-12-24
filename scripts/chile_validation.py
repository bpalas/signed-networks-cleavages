"""Blind readings of Chile v5: is the topic right and is the sign right?

    python -m scripts.chile_validation draw      # private forms and key, outside Git
    python -m scripts.chile_validation page      # the same cases for human readers
    python -m scripts.chile_validation pending   # disagreements for a third reader
    python -m scripts.chile_validation measure   # aggregates only
    python -m scripts.chile_validation compare signos_A.csv

Sample A comes from the provisional headline layers of experiment 06. Sample B reuses the 220
cases drawn for the human readers of the policy taxonomy, whose own forms are never opened.
"""

import argparse
import json
import os
import re
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import DATA_INTERIM, DATA_RAW, ROOT

from scripts.chile_topics import normalize
from scripts.layer_bench import CHILE
from scripts.policy_layers import LAYERS

RAW = DATA_RAW / "red-v5-chile"
CONTEXT = DATA_INTERIM / "chile_context.parquet"  # written by chile_topics
HUMAN = DATA_INTERIM / "revision_capas_v1"
FOLDER = DATA_INTERIM / "validacion_chile"  # ignored by Git
READ = DATA_INTERIM / "validacion_chile_lecturas"
CORE = ("pensiones", "seguridad", "salud", "educacion")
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
    keep = ["article_id", "evidence_quote", "title", "context"]
    spans = pd.read_parquet(CONTEXT, columns=keep).drop_duplicates()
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


def texts(sample):
    """The cases as the readers saw them."""
    text = "".join((FOLDER / f"{sample}_{n}.txt").read_text() for n in range(1, 5))
    starts = [m.start() for m in re.finditer(r"(?m)^\[\d+\] ", text)] + [len(text)]
    return {int(text[a + 1 : text.index("]", a)]): text[a:b] for a, b in pairwise(starts)}


def page():
    """Offline page for the human readers. It holds private texts and never the key."""
    os.umask(0o077)
    version = json.loads((HUMAN / "version.json").read_text())
    b = pd.read_csv(HUMAN / "lector_A.csv", usecols=["caso", "extracto", "entorno"]).fillna("")
    shape = r"\[(\d+)\] (\d+) · A = (.*) · B = (.*)\nTITULAR: (.*)\nCITA: (.*)\nENTORNO: (.*)"
    names = ["caso", "year", "a", "b", "title", "extracto", "entorno"]
    a = pd.DataFrame([re.match(shape, c).groups() for c in texts("A").values()], columns=names)
    a = a.astype({"caso": int}).replace({"entorno": {"(no disponible)": ""}})
    data = {
        "version": version["fingerprint"],
        "topics": version["temas"],
        "relations": ["positiva", "negativa", "neutra", "sin_relacion", "insuficiente"],
        "sets": {
            "A": {
                "title": "Temas y signos (270)",
                "file": "signos",
                "relation": True,
                "cases": a.to_dict("records"),
            },
            "B": {"title": "Temas (220)", "file": "lector", "cases": b.to_dict("records")},
        },
    }
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = Path(__file__).with_name("chile_reading.html").read_text()
    (FOLDER / "leer.html").write_text(html.replace("__DATA__", text))
    print(FOLDER / "leer.html", len(a), len(b))


# ---------------------------------------------------------------- readings


def readings(sample):
    """Answers of both readers and of the third one, who only sees their disagreements."""
    one, two = (pd.read_csv(READ / f / f"{sample}.csv").set_index("caso") for f in ("uno", "dos"))
    if not one.index.sort_values().equals(two.index.sort_values()):
        raise ValueError("The readers did not answer the same cases")
    third = READ / "tres" / f"{sample}.csv"
    return one, two.loc[one.index], pd.read_csv(third).set_index("caso") if third.exists() else None


def kappa(a, b):
    """Cohen's kappa."""
    a, b = np.asarray(a), np.asarray(b)
    values = np.unique(np.r_[a, b])
    chance = sum((a == v).mean() * (b == v).mean() for v in values)
    return ((a == b).mean() - chance) / (1 - chance)


def settle(one, two, third, field):
    """The shared answer, or the one of the third reader when they differ."""
    out = one[field].where(one[field] == two[field])
    if third is not None:
        out = out.fillna(third[field].reindex(out.index))
    return out


def wilson(hits, n, z=1.96):
    p, d = hits / n, 1 + z**2 / n
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / d
    return (p + z**2 / (2 * n)) / d - half, (p + z**2 / (2 * n)) / d + half


def pending():
    """Text of the disagreements for the third reader, with both answers in random order."""
    os.umask(0o077)
    rng = np.random.default_rng(709)
    for sample, fields in (("A", ["tema", "relacion"]), ("B", ["tema"])):
        one, two, _ = readings(sample)
        cases = texts(sample)
        rows = []
        for caso in one.index[(one[fields] != two[fields]).any(axis=1)]:
            notes = []
            for f in fields:
                pair = [one.loc[caso, f], two.loc[caso, f]]
                if pair[0] != pair[1]:
                    notes.append(f"{f}: " + " / ".join(rng.permutation(pair)))
            rows.append(cases[caso].strip() + "\nEN DISPUTA → " + "; ".join(notes))
        (FOLDER / f"{sample}_disputas.txt").write_text("\n\n".join(rows) + "\n")
        print(sample, len(rows), "of", len(one))


def rate(rows, name, hits):
    low, high = wilson(hits.sum(), len(hits)) if len(hits) else (np.nan, np.nan)
    rows.append((name, int(hits.sum()), len(hits), hits.mean(), low, high))


def compare(path):
    """A person's file, complete or not, against the settled answers of the models."""
    person = pd.read_csv(path).set_index("caso")
    sample = "A" if "relacion" in person else "B"
    one, two, third = readings(sample)
    for field in [f for f in ("tema", "relacion", "actores") if f in person]:
        x = person[field].dropna()
        model = settle(one, two, third if field != "actores" else None, field).loc[x.index]
        x, model = x[model.notna()], model.dropna()
        print(f"{field}: {len(x)} cases, {(x == model).mean():.0%}, kappa {kappa(x, model):.2f}")


def measure():
    a1, a2, a3 = readings("A")
    b1, b2, b3 = readings("B")
    key = pd.read_csv(KEY / "clave_A.csv").set_index("caso").loc[a1.index]
    v1 = pd.read_csv(HUMAN / "clave.csv").set_index("caso").loc[b1.index]
    agree = [
        (name, len(x), (x[f] == y[f]).mean(), kappa(x[f], y[f]))
        for name, x, y, f in (
            ("A topic", a1, a2, "tema"),
            ("A sign", a1, a2, "relacion"),
            ("B topic", b1, b2, "tema"),
        )
    ]
    agree = pd.DataFrame(agree, columns=["answer", "cases", "agreement", "kappa"])
    topic, sign, frozen = (
        settle(a1, a2, a3, "tema"),
        settle(a1, a2, a3, "relacion"),
        settle(b1, b2, b3, "tema"),
    )
    signed, rows = key.sign != 0, []
    second = pd.concat([a1.segundo_tema, a2.segundo_tema, a1.tema, a2.tema], axis=1)
    loose = second.eq(key.layer, axis=0).any(axis=1)
    for k in CHILE:
        m = signed & key.layer.eq(k)
        rate(rows, f"headline {k}", topic[m].eq(k))
    rate(rows, "headline, all", topic[signed].eq(key.layer[signed]))
    rate(rows, "headline, any answer of any reader", loose[signed])
    for name, m in (("near the quote", key.near), ("only in the headline", ~key.near)):
        rate(rows, f"headline, word {name}", topic[signed & m].eq(key.layer[signed & m]))
    for k in CORE:
        rate(rows, f"taxonomy {k}", frozen[v1.part.eq(k)].eq(k))
    chance = v1.part.eq("azar")
    given, asked = v1.layer.isin(LAYERS) & chance, frozen.isin(LAYERS) & chance
    rate(rows, "taxonomy, random cases, assigned layer is right", frozen[given].eq(v1.layer[given]))
    rate(rows, "taxonomy, random cases, issue found", v1.layer[asked].eq(frozen[asked]))
    word = {1: "positiva", -1: "negativa"}
    for value, name in word.items():
        m = key.sign.eq(value)
        rate(rows, f"sign {name} confirmed", sign[m].eq(name))
        rate(rows, f"sign {name} reversed", sign[m].eq(word[-value]))
        rate(rows, f"sign {name} without sign", ~sign[m].isin(list(word.values())))
    rate(rows, "neutral without sign", ~sign[~signed].isin(list(word.values())))
    for name, x in (("one", a1), ("two", a2)):
        rate(rows, f"right actors, reader {name}", x.actores[signed].eq("si"))
        rate(rows, f"headline, reader {name}", x.tema[signed].eq(key.layer[signed]))
        both = x.relacion[signed].eq(key.sign[signed].map(word))
        rate(rows, f"sign confirmed, reader {name}", both)
    rates = pd.DataFrame(rows, columns=["measure", "hits", "cases", "share", "low", "high"])
    names = [*CHILE, "politica", "resto"]
    read = topic[signed].where(topic[signed].isin(names), "resto")
    confusion = pd.crosstab(key.layer[signed], read).reindex(columns=names, fill_value=0)
    agree.to_csv(OUT / "agreement.csv", index=False, float_format="%.4f")
    rates.to_csv(OUT / "quality.csv", index=False, float_format="%.4f")
    confusion.to_csv(OUT / "topic-confusion.csv")
    for t in (agree, rates, confusion):
        print(t.round(3).to_string(), "\n")
    print(sign[signed].groupby(key.sign[signed]).value_counts().unstack().to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["draw", "page", "pending", "measure", "compare"])
    parser.add_argument("file", nargs="?", help="CSV downloaded from the page, for compare")
    args = parser.parse_args()
    if args.step == "compare":
        compare(args.file)
    else:
        {"draw": forms, "page": page, "pending": pending, "measure": measure}[args.step]()

"""Explore Chilean news topics before reading the signs of political ties."""

import re
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from scripts.chile_v5 import HASHES, ROOT, verify

CACHE = Path("data/interim/chile_context.parquet")


def normalize(text):
    return " ".join((text or "").split())


def locate(body, quote, radius=200):
    """Find a unique span and return its surroundings without the quote."""
    start = body.find(quote)
    if not quote or start < 0 or body.find(quote, start + 1) >= 0:
        return ""
    end = start + len(quote)
    return body[max(0, start - radius) : start] + " … " + body[end : end + radius]


def extract():
    for name in HASHES:
        verify(ROOT / name)
    edges = pd.read_parquet(
        ROOT / "edges.parquet",
        columns=["article_id", "period", "from_aid", "to_aid", "evidence_quote", "quote_verbatim"],
        filters=[
            ("from_type", "=", "roster_actor"),
            ("to_type", "=", "roster_actor"),
            ("period", "<", "2026"),
        ],
    )
    edges["evidence_quote"] = edges.evidence_quote.map(normalize)
    by_article = edges.groupby("article_id").evidence_quote.unique().to_dict()
    source = pq.ParquetFile(ROOT / "articles_text_v5.parquet")
    rows = []
    for batch in source.iter_batches(batch_size=4096, columns=["article_id", "title", "body"]):
        for article, title, body in zip(*[c.to_pylist() for c in batch.columns], strict=True):
            if article in by_article:
                full = normalize(body)
                for quote in by_article[article]:
                    rows.append((article, quote, normalize(title), locate(full, quote)))
    keys = ["article_id", "evidence_quote"]
    spans = pd.DataFrame(rows, columns=keys + ["title", "context"])
    data = edges.merge(spans, on=keys, validate="m:1", how="left")
    if data.context.isna().any():
        raise ValueError("Missing article")
    return data


def read():
    if not CACHE.exists():
        data = extract()
        CACHE.parent.mkdir(exist_ok=True, parents=True)
        data.to_parquet(CACHE, index=False)
        CACHE.chmod(0o600)
    return pd.read_parquet(CACHE)


def discover(data):
    from sklearn.decomposition import NMF
    from sklearn.feature_extraction.text import TfidfVectorizer

    early = data[(data.period < "2022") & data.context.ne("")].copy()
    early = early.sample(frac=1, random_state=17).drop_duplicates("article_id")
    early["block"] = early.period.str[:4]
    sample = pd.concat([part.head(4500) for _, part in early.groupby("block")])

    # Ignore capitalized names and party acronyms. Restore selected policy terms.
    def words(text):
        allowed = {"AFP", "CAE", "SII", "PSU", "FONASA", "ISAPRES", "COVID", "PGU", "IVA", "TPP"}
        return " ".join(
            w.lower()
            for w in re.findall(r"[A-Za-zÁÉÍÓÚÑáéíóúñü]{3,}", text)
            if w.islower() or w in allowed
        )

    corpus = (sample.evidence_quote + " " + sample.context).map(words)
    vectorizer = TfidfVectorizer(
        strip_accents="unicode",
        min_df=35,
        max_df=0.14,
        sublinear_tf=True,
        token_pattern=r"(?u)\b\w{4,}\b|\bafp\b|\bcae\b|\biva\b",
    )
    x = vectorizer.fit_transform(corpus)
    model = NMF(n_components=32, init="nndsvda", max_iter=180, random_state=87, tol=0.001)
    model.fit(x)
    terms = vectorizer.get_feature_names_out()
    return pd.DataFrame(
        {
            "component": range(1, len(model.components_) + 1),
            "terms": [" ".join(terms[r.argsort()[-10:][::-1]]) for r in model.components_],
        }
    )


# Policy subjects only. Parliamentary procedures and campaigns may cut across subjects.
PATTERNS = {
    "pensiones": r"pensiones|pension de vejez|pensionados?|afps?|jubilaci\w*|previsional\w*|pgu|retiro de (?:los )?fondos",
    "seguridad": r"delincuen\w*|seguridad (?:publica|ciudadana)|crimen organizado|criminalidad|narcotraf\w*|homicidios?|robos? con violencia|control de armas",
    "educacion": r"educa(?:cion|cional|tiv)\w*|universitari\w*|fin al cae|credito con aval|gratuidad universitaria|docentes?|escolares?|colegios?|liceos?",
    "salud": r"salud|isapres?|fonasa|hospital(?:es)?|listas? de espera|vacuna\w*|pandemia|covid\w*|coronavirus|cuarentena\w*",
    "tributacion": r"tributari\w*|impuestos?|evasion|elusion|iva|royalty",
    "trabajo": r"reforma laboral|jornada (?:de trabajo|laboral)|negociacion colectiva|sindicatos?|sindical\w*|salario minimo|sueldo minimo|40 horas|codigo del trabajo|desempleo",
    "migracion": r"migra(?:cion|nte|tori)\w*|inmigra\w*|extranjeria|expulsion de extranjeros|ingresos? irregulares?",
    "ambiente": r"medio ambiente|ambiental\w*|cambio climatico|sequia|escasez hidrica|zonas? de sacrificio|contaminacion|glaciares?|descarbonizacion",
    "constitucion": r"constituyente\w*|nueva constitucion|proceso constitucional|plebiscito constitucional|convencion constitucional|consejo constitucional|asamblea constitucional|texto constitucional",
    "genero": r"aborto|interrupcion del embarazo|violencia de genero|femicidio\w*|identidad de genero|matrimonio igualitario|diversidad sexual|derechos reproductivos|paridad de genero",
}


def classify(text):
    """Return one label per text, with separate codes for ambiguous and unmatched cases."""
    normalized = (
        text.fillna("")
        .str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("ascii")
    )
    masks = [
        normalized.str.contains(rf"\b(?:{pattern})\b").to_numpy() for pattern in PATTERNS.values()
    ]
    hits = pd.DataFrame(dict(zip(PATTERNS, masks, strict=True)))
    count = hits.sum(axis=1)
    return hits.idxmax(axis=1).where(count == 1, "mixed").mask(count == 0, "unknown")


def assign(data):
    located = data[data.context.ne("")].reset_index(drop=True)
    fields = (
        located[["article_id", "evidence_quote", "title", "context"]]
        .drop_duplicates()
        .reset_index(drop=True)
    )
    fields["headline"] = classify(fields.title)
    fields["direct"] = classify(fields.evidence_quote)
    fields["local"] = classify(fields.evidence_quote + " | " + fields.context)
    # Prefer consistency in the local window. A second topic anywhere makes it ambiguous.
    fields["source"] = "context"
    fields.loc[fields.direct.isin(PATTERNS), "source"] = "quote"
    fields.loc[~fields.local.isin(PATTERNS), "source"] = "unresolved"
    labels = fields.drop(columns=["title", "context"])
    return located.merge(labels, on=["article_id", "evidence_quote"], validate="m:1")


def summarize(data):
    data = data.assign(year=data.period.str[:4].astype(int))
    data["block"] = 2014 + (data.year - 2014) // 4 * 4
    data["low"] = data[["from_aid", "to_aid"]].min(axis=1)
    data["high"] = data[["from_aid", "to_aid"]].max(axis=1)
    for (block, topic), g in data[data.local.isin(PATTERNS)].groupby(["block", "local"]):
        title = data[(data.block == block) & (data.headline == topic)]
        explicit = g[g.source == "quote"]
        yield {
            "block": block,
            "topic": topic,
            "records": len(g),
            "direct": len(explicit),
            "articles": g.article_id.nunique(),
            "pairs": len(g.drop_duplicates(["low", "high"])),
            "actors": len(set(g.low) | set(g.high)),
            "semesters": g.period.nunique(),
            "headline": len(title),
            "same_title": g.headline.eq(topic).sum(),
            "other_title": (g.headline.isin(PATTERNS) & g.headline.ne(topic)).sum(),
            "top_article": g.article_id.value_counts().max(),
        }


def comparisons(data):
    from itertools import combinations

    latest = data[data.period >= "2022"]
    groups = {}
    for topic, g in latest[latest.local.isin(PATTERNS)].groupby("local"):
        groups[topic] = (set(g.from_aid) | set(g.to_aid), set(g.article_id))
    for a, b in combinations(groups, 2):
        left, la = groups[a]
        right, ra = groups[b]
        yield {
            "a": a,
            "b": b,
            "actors_common": len(left & right),
            "actors_union": len(left | right),
            "shared_articles": len(la & ra),
        }


if __name__ == "__main__":
    out = Path("results")
    data = read()
    discover(data).to_csv(out / "early-topics.csv", index=False)
    marked = assign(data)
    pd.DataFrame(summarize(marked)).to_csv(out / "topic-coverage.csv", index=False)
    pd.DataFrame(comparisons(marked)).to_csv(out / "topic-common.csv", index=False)
    core = ["educacion", "salud", "seguridad", "pensiones"]
    for start in (2014, 2018, 2022):
        years = marked.period.str[:4].astype(int)
        subset = marked[years.between(start, start + 3) & marked.local.isin(core)]
        groups = [set(g.from_aid) | set(g.to_aid) for _, g in subset.groupby("local")]
        print(
            start,
            "actors in all four topics",
            len(set.intersection(*groups)) if len(groups) == 4 else 0,
        )
    print(marked.source.value_counts())
    print(marked.local.value_counts())

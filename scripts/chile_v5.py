"""Private Chile v5 inputs. Only aggregate metrics go to stdout."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

from scripts.un_transfer import axis, holm, permute, side

ROOT = Path("data/raw/red-v5-chile")
REV = "61fd0cafc85a4fad812233a96da290761bdf7313"
HASHES = {
    "edges.parquet": "6e06e664ce058e9fedd8385ae5b30d16d24e257d669ce6249267073bc1916639",
    "articles_text_v5.parquet": "148ac1af5bae819da3d755866d5ed65141ee653187a82534c30ad4213704a40a",
}
TOPICS = ("pensions", "security")


def verify(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASHES[path.name]:
            raise ValueError("Unexpected version")


def labels(series):
    text = (
        series.fillna("")
        .str.lower()
        .str.normalize("NFKD")
        .str.encode("ascii", "ignore")
        .str.decode("ascii")
        .str.strip()
    )
    pension = text.str.contains(
        r"\b(?:pension(?:es|ad[oa]s?)?|afps?|jubil\w*|previsional(?:es)?)\b"
    )
    safety = text.str.contains(
        r"\b(?:delincuen\w*|seguridad publica|crimen(?:es)?|criminalidad|narcotraf\w*|carabineros?)\b"
    )
    return np.select(
        [text.eq("") | (pension & safety), pension, safety], ["exclude", *TOPICS], default="train"
    )


def body_exclusions():
    source = pq.ParquetFile(ROOT / "articles_text_v5.parquet")
    pattern = "pensi[oó]n|afp|jubil|previsional|delincuen|seguridad +p[uú]blica|cr[ií]men|criminalidad|narcotr[aá]f|carabinero"
    excluded = set()
    for batch in source.iter_batches(batch_size=4096, columns=["article_id", "body"]):
        body = pc.fill_null(batch.column("body"), "")
        hits = pc.or_(pc.equal(body, ""), pc.match_substring_regex(body, pattern, ignore_case=True))
        excluded.update(pc.filter(batch.column("article_id"), hits).to_pylist())
    return excluded


def load():
    for name in HASHES:
        verify(ROOT / name)
    articles = pd.read_parquet(
        ROOT / "articles_text_v5.parquet", columns=["article_id", "title", "period"]
    )
    articles["layer"] = labels(articles.pop("title"))
    edges = pd.read_parquet(
        ROOT / "edges.parquet",
        columns=[
            "article_id",
            "period",
            "from_aid",
            "to_aid",
            "from_type",
            "to_type",
            "sign",
            "quote_verbatim",
        ],
    )
    data = edges.merge(articles, on=["article_id", "period"], validate="m:1", how="left")
    if data.layer.isna().any() or articles.article_id.nunique() != len(articles):
        raise ValueError("Article key or period mismatch")
    data = data[
        (data.from_type == "roster_actor")
        & (data.to_type == "roster_actor")
        & (data.sign != 0)
        & (data.layer != "exclude")
        & (data.period < "2026")
    ].copy()
    data["year"] = 2014 + 4 * ((data.period.str[:4].astype(int) - 2014) // 4)
    data[["i", "j"]] = np.sort(data[["from_aid", "to_aid"]].to_numpy(int), axis=1)
    data["strict"] = (data.layer != "train") | ~data.article_id.isin(body_exclusions())
    return data


def aggregate(data):
    keys = ["year", "layer", "i", "j"]
    by_article = data.groupby(keys + ["article_id"]).sign.sum()
    votes = np.sign(by_article[by_article != 0]).groupby(level=keys).sum()
    return np.sign(votes[votes != 0]).reset_index()


def fit(train):
    ids = np.union1d(train.i, train.j)
    graph = np.zeros((len(ids), len(ids)))
    i, j = np.searchsorted(ids, train.i), np.searchsorted(ids, train.j)
    graph[i, j] = graph[j, i] = train.sign
    deg = abs(graph).sum(axis=1)
    keep = deg >= 5
    scores = side(axis(graph[keep][:, keep]))
    # Degree bins 5–9, 10–19, 20–39, 40+. Positive share in fifths.
    strata = np.digitize(deg[keep], [10, 20, 40]) * 5 + np.minimum(
        4, ((graph[keep] > 0).sum(axis=1) * 5 / deg[keep]).astype(int)
    )
    out = pd.DataFrame({"z": scores, "strata": strata}, index=ids[keep])
    return out[out.z != 0]


def score(z, i, j, y):
    if not ((y == 1).any() and (y == -1).any()):
        return np.full(len(z), np.nan)
    same = z[:, i] == z[:, j]
    return 0.5 * (same[:, y == 1].mean(axis=1) + (~same[:, y == -1]).mean(axis=1))


def evaluate(panel, test, draws, old=None):
    i = panel.index.get_indexer(test.i)
    j = panel.index.get_indexer(test.j)
    ok = (i >= 0) & (j >= 0)
    i, j, y = i[ok], j[ok], test.sign.to_numpy()[ok]
    row = {
        "available": len(test),
        "pairs": len(y),
        "positive": (y > 0).sum(),
        "actors": len(np.union1d(i, j)),
    }
    values = score(draws, i, j, y)
    if old is not None:
        return {**row, "score": values[0], "lag": values[1]}
    return {
        **row,
        "score": values[0],
        "reference": values[1:].mean(),
        "p": (values >= values[0]).mean() if np.isfinite(values[0]) else 1.0,
    }


def unseen(test, data, year):
    seen = data.loc[(data.year == year) & (data.layer == "train"), ["i", "j"]].drop_duplicates()
    return test.merge(seen, how="left", indicator=True).query('_merge=="left_only"')


def run(data):
    for sample in ("full", "new_pairs", "verbatim", "body_filter"):
        subset = data
        if sample == "verbatim":
            subset = data[data.quote_verbatim]
        if sample == "body_filter":
            subset = data[data.strict]
        edges = aggregate(subset)
        previous = None
        rows = []
        for year, block in edges.groupby("year"):
            train = block[block.layer == "train"]
            panel = fit(train)
            z = panel.z.to_numpy()
            draws = np.vstack(
                (z, permute(np.random.default_rng(8300 + year), z, panel.strata.to_numpy()))
            )
            current = []
            for topic in TOPICS:
                test = block[block.layer == topic]
                if sample == "new_pairs":
                    test = unseen(test, data, year)
                row = evaluate(panel, test, draws)
                row.update(
                    sample=sample,
                    year=year,
                    topic=topic,
                    panel=len(panel),
                    smaller=min((z > 0).sum(), (z < 0).sum()),
                )
                if previous is not None and sample == "full":
                    common = panel.join(previous.z.rename("old"), how="inner")
                    predictions = common[["z", "old"]].to_numpy().T
                    result = evaluate(common, test, predictions, old=True)
                    same = (common.z == common.old).mean()
                    row.update(
                        common=len(common),
                        agreement=max(same, 1 - same),
                        matched=result["pairs"],
                        now=result["score"],
                        past=result["lag"],
                    )
                current.append(row)
            rows.extend(current)
            previous = panel
        frame = pd.DataFrame(rows)
        joint = frame.groupby("year").p.max()
        frame["holm"] = frame.year.map(pd.Series(holm(joint.to_numpy()), index=joint.index))
        yield frame


if __name__ == "__main__":
    print(pd.concat(run(load())).to_csv(index=False, float_format="%.6f"), end="")

"""Does the Chile v5 axis predict held-out signs better than coalition labels?

Protocol in docs/research/chile-coalitions.md. Private inputs, aggregates to stdout.
Edges from 2026 are filtered out while reading and never loaded.
"""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

import numpy as np
import pandas as pd

from scripts.chile_coalitions import OUT as LABELS
from scripts.chile_v5 import HASHES, ROOT, TOPICS, fit, labels, score, verify
from scripts.un_transfer import holm

SEED = 271828
RESAMPLES, PERMUTATIONS, WORKERS = 2000, 9999, 4
MINIMUM = 30  # pairs per sign, from B2
VERSIONS = {"coalition": "coalition", "pole": "pole", "government": "coalition_in_government"}
CONTRASTS = {
    "C1_2014": (2014, 2014),
    "C1_2018": (2018, 2018),
    "C1_2022": (2022, 2022),
    "C2_2014_2018": (2014, 2018),
    "C2_2018_2022": (2018, 2022),
}


@dataclass
class Cell:
    """Article votes on pairs of actors. `same` holds +1, -1 or 0 (no label) per version."""

    i: np.ndarray
    j: np.ndarray
    pair: np.ndarray
    article: np.ndarray
    sign: np.ndarray
    same: dict
    dated: np.ndarray


def load():
    for name in HASHES:
        verify(ROOT / name)
    before = [("period", "<", "2026")]
    articles = pd.read_parquet(
        ROOT / "articles_text_v5.parquet", columns=["article_id", "title", "period"], filters=before
    )
    articles["layer"] = labels(articles.pop("title"))
    signed = [("from_type", "==", "roster_actor"), ("to_type", "==", "roster_actor")]
    edges = pd.read_parquet(
        ROOT / "edges.parquet",
        columns=["article_id", "period", "from_aid", "to_aid", "sign"],
        filters=[*before, *signed, ("sign", "!=", 0)],
    )
    data = edges.merge(articles, on=["article_id", "period"], validate="m:1", how="left")
    if data.layer.isna().any() or not data.period.between("2014H1", "2025H2").all():
        raise ValueError("Article mismatch or reserved period")
    data["year"] = 2014 + 4 * ((data.period.str[:4].astype(int) - 2014) // 4)
    data[["i", "j"]] = np.sort(data[["from_aid", "to_aid"]].to_numpy(int), axis=1)
    return data


def label_codes(table, sample):
    """One actor by half-year matrix per version, -1 where there is no label."""
    table = table.copy()
    if sample == "dated":
        table.loc[table.evidence != "fechada", list(VERSIONS.values())] = None
    if sample == "office":
        inside = (table.party == "IND") & (table.in_office == 1)
        table.loc[inside, "coalition_in_government"] = 1
    out = {}
    for version, column in VERSIONS.items():
        table["code"] = pd.factorize(table[column])[0]
        out[version] = table.pivot(index="aid", columns="period", values="code")
    return out


def same_label(codes, i, j, period):
    """+1 if both actors share the label in that half-year, -1 if not, 0 if unknown."""
    table, column = codes.fillna(-1).to_numpy(), codes.columns.get_indexer(period)
    if not table.size:
        return np.zeros(len(column), dtype=int)

    def label(actors):
        row = codes.index.get_indexer(actors)
        # An absent actor or half-year is unknown. As an index, -1 would read the last one.
        return np.where((row < 0) | (column < 0), -1, table[row, column])

    a, b = label(i), label(j)
    return np.where((a < 0) | (b < 0), 0, np.where(a == b, 1, -1))


def article_votes(data, table):
    """Majority sign per article and pair, with the coalition forecast of its half-year."""
    keys = ["year", "layer", "article_id", "period", "i", "j"]
    rows = np.sign(data[data.layer != "exclude"].groupby(keys).sign.sum())
    rows = rows[rows != 0].reset_index()
    for sample in ("main", "dated", "office"):
        for version, codes in label_codes(table, sample).items():
            rows[f"{sample}_{version}"] = same_label(codes, rows.i, rows.j, rows.period)
    rows["dated"] = rows.dated_coalition != 0
    rows["article"] = rows.groupby("year").article_id.transform(lambda x: pd.factorize(x)[0])
    actors = np.sort(table.aid.unique())
    rows["i"], rows["j"] = np.searchsorted(actors, rows.i), np.searchsorted(actors, rows.j)
    return rows, actors


def cell(rows):
    pair, keys = pd.factorize(pd.MultiIndex.from_arrays([rows.i, rows.j]))
    i, j = np.array(keys.tolist(), dtype=int).reshape(-1, 2).T
    names = [f"{s}_{v}" for s in ("main", "dated", "office") for v in VERSIONS]
    return Cell(
        i,
        j,
        pair,
        rows.article.to_numpy(),
        rows.sign.to_numpy(),
        {k: rows[k].to_numpy() for k in names},
        rows.dated.to_numpy(),
    )


def majority(c, votes, weights=None):
    votes = votes if weights is None else votes * weights[c.article]
    return np.sign(np.bincount(c.pair, votes, len(c.i)))


def camps(c, n, weights=None):
    """Regularized spectral camp of each actor, 0 outside the panel, and its null stratum."""
    y = majority(c, c.sign, weights)
    panel = fit(pd.DataFrame({"i": c.i, "j": c.j, "sign": y})[y != 0])
    z, strata = np.zeros(n), np.zeros(n, dtype=int)
    z[panel.index], strata[panel.index] = panel.z, panel.strata
    return z, strata


def balanced(forecast, y, w):
    with np.errstate(invalid="ignore"):
        return np.mean(
            [(w * (y == s) * (forecast == s)).sum() / (w * (y == s)).sum() for s in (1, -1)]
        )


def compare(c, column, z, articles=None, actors=None):
    """Balanced accuracy of axis and coalition on the pairs where both give a forecast."""
    y, rival = majority(c, c.sign, articles), majority(c, c.same[column], articles)
    axis = z[c.i] * z[c.j]
    w = (y != 0) & (rival != 0) & (axis != 0)
    if actors is not None:
        w = w * actors[c.i] * actors[c.j]
    return balanced(axis, y, w), balanced(rival, y, w)


def training_scores(c, sample, articles=None):
    """Score of each version on the training pairs where all three give a forecast."""
    y = majority(c, c.sign, articles)
    rivals = {v: majority(c, c.same[f"{sample}_{v}"], articles) for v in VERSIONS}
    w = (y != 0) & np.all([r != 0 for r in rivals.values()], axis=0)
    return {v: balanced(r, y, w) for v, r in rivals.items()}


def unseen(rows, seen, actors):
    """Rows of pairs that are absent from `seen`, raw records before resolving ties."""
    n = len(actors)
    known = np.searchsorted(actors, seen.i) * n + np.searchsorted(actors, seen.j)
    return rows[~(rows.i * n + rows.j).isin(np.unique(known))]


def design(data, rows, actors):
    """Training cells, test cells and the list of comparisons."""
    train = {y: cell(x) for y, x in rows[rows.layer == "train"].groupby("year")}
    raw = data[data.layer == "train"]
    jobs, cells = [], {}
    for name, (source, year) in CONTRASTS.items():
        chosen = {}
        for sample in ("main", "dated", "office"):
            scores = training_scores(train[source], sample)
            chosen[sample] = max(scores, key=scores.get)
            if sample == "main":
                main_scores = scores
        for topic in TOPICS:
            test = rows[(rows.year == year) & (rows.layer == topic)]
            fitted = rows[(rows.year == source) & (rows.layer == "train")]
            if set(test.article_id) & set(fitted.article_id):
                raise ValueError("Test article used in the fit")
            if source == year:
                new = unseen(test, raw[raw.year == year], actors)
            else:
                test = unseen(test, raw[raw.year == source], actors)
                new = unseen(test, data[data.year < year], actors)
            cells[name, topic, "all"] = cell(test)
            cells[name, topic, "new"] = cell(new)
            base = {"contrast": name, "source": source, "year": year, "topic": topic}
            for version in VERSIONS:
                jobs.append(
                    {
                        **base,
                        "sample": "main",
                        "version": version,
                        "chosen": version == chosen["main"],
                        "train_score": main_scores[version],
                        "cell": "all",
                        "column": f"main_{version}",
                    }
                )
            for sample, part, prefix in (
                ("dated", "all", "dated"),
                ("office", "all", "office"),
                ("new_pairs", "new", "main"),
            ):
                version = chosen[prefix]
                jobs.append(
                    {
                        **base,
                        "sample": sample,
                        "version": version,
                        "chosen": True,
                        "cell": part,
                        "column": f"{prefix}_{version}",
                    }
                )
            if source == year:
                cells[name, topic, "within"] = cell(test[test.main_coalition == 1])
                jobs.append(
                    {
                        **base,
                        "sample": "within",
                        "version": "coalition",
                        "chosen": True,
                        "cell": "within",
                        "column": "main_coalition",
                    }
                )
    return train, cells, jobs


STATE = {}


def share(state):
    """Fill the state of one worker process."""
    STATE.update(state)


def replicate(r):
    """Resample actors and articles together, refit the axis and repeat every comparison."""
    rng = np.random.default_rng([SEED, 1, r])
    n = STATE["actors"]
    actors = np.bincount(rng.integers(n, size=n), minlength=n)
    articles = {
        y: np.bincount(rng.integers(m, size=m), minlength=m) for y, m in STATE["articles"].items()
    }
    z = {y: camps(c, n, articles[y])[0] for y, c in STATE["train"].items()}
    out = []
    for job in STATE["jobs"]:
        c = STATE["cells"][job["contrast"], job["topic"], job["cell"]]
        for side in (z[job["source"]], STATE["z"][job["source"]]):
            a, b = compare(c, job["column"], side, articles[job["year"]], actors)
            out.append(a - b)
    picks = []
    for y, c in STATE["train"].items():
        scores = training_scores(c, "main", articles[y])
        picks.append(max(scores, key=scores.get))
    return np.reshape(out, (-1, 2)), picks


def permutations(rng, z, strata):
    """Camps shuffled within strata, the original first. Actors without a camp stay at 0."""
    out = np.tile(z.astype(np.int8), (PERMUTATIONS + 1, 1))
    for group in np.unique(strata[z != 0]):
        mask = (z != 0) & (strata == group)
        out[1:, mask] = rng.permuted(out[1:, mask], axis=1)
    return out


def describe(c, column, z, draws):
    """Counts, losses, precision and recall per sign, and the stratified null of the axis."""
    y, rival = majority(c, c.sign), majority(c, c.same[column])
    axis = z[c.i] * z[c.j]
    known = np.bincount(c.pair, c.same[column] != 0, len(c.i)) > 0
    undated = np.bincount(c.pair, (c.same[column] != 0) & ~c.dated, len(c.i)) > 0
    pool, ok = y != 0, (y != 0) & (rival != 0) & (axis != 0)
    row = {
        "available": pool.sum(),
        "no_axis": (pool & (axis == 0)).sum(),
        "no_coalition": (pool & (rival == 0)).sum(),
        "coalition_ties": (pool & known & (rival == 0)).sum(),
        "pairs": ok.sum(),
        "positive": (ok & (y > 0)).sum(),
        "negative": (ok & (y < 0)).sum(),
        "actors": len(np.union1d(c.i[ok], c.j[ok])),
        "dated_share": (ok & ~undated).sum() / max(ok.sum(), 1),
        "same_forecast": (ok & (axis == rival)).sum() / max(ok.sum(), 1),
    }
    row["axis"], row["rival"] = compare(c, column, z)
    row["difference"] = row["axis"] - row["rival"]
    for name, forecast in (("axis", axis), ("rival", rival)):
        for sign, word in ((1, "positive"), (-1, "negative")):
            hit = (ok & (forecast == sign) & (y == sign)).sum()
            row[f"{name}_precision_{word}"] = hit / max((ok & (forecast == sign)).sum(), 1)
            row[f"{name}_recall_{word}"] = hit / max((ok & (y == sign)).sum(), 1)
    values = score(draws, c.i[ok], c.j[ok], y[ok])
    row["null"] = values[1:].mean()
    row["p"] = (values >= values[0] - 1e-12).mean() if np.isfinite(values[0]) else 1.0
    return row


def read(frame):
    """Joint p over both topics, Holm over the contrasts of a sample, and the fixed reading."""
    frame["determined"] = frame[["positive", "negative"]].min(axis=1) >= MINIMUM
    frame["p_joint"] = frame["p_holm"] = np.nan
    for _, x in frame[frame.chosen].groupby("sample"):
        joint = x.assign(p=x.p.where(x.determined, 1.0)).groupby("contrast").p.max()
        adjusted = pd.Series(holm(joint.to_numpy()), index=joint.index)
        frame.loc[x.index, "p_joint"] = x.contrast.map(joint)
        frame.loc[x.index, "p_holm"] = x.contrast.map(adjusted)
    frame["reading"] = np.where(frame.low > 0, "above_zero", "not_above_zero")
    within = frame["sample"] == "within"
    gain = (frame.axis > frame["null"]).groupby([frame["sample"], frame.contrast]).transform("all")
    transfer = np.where((frame.p_holm <= 0.05) & gain, "transfer", "no_transfer")
    frame["reading"] = frame.reading.where(~within, transfer)
    frame["reading"] = frame.reading.where(frame.determined, "undetermined")
    return frame


def run(data, table, resamples=RESAMPLES, workers=WORKERS):
    rows, actors = article_votes(data, table)
    train, cells, jobs = design(data, rows, actors)
    n = len(actors)
    fits = {y: camps(c, n) for y, c in train.items()}
    draws = {
        name: permutations(np.random.default_rng([SEED, 0, k]), *fits[source])
        for k, (name, (source, _)) in enumerate(CONTRASTS.items())
    }
    results = [
        {
            **job,
            **describe(cells[key], job["column"], fits[job["source"]][0], draws[job["contrast"]]),
        }
        for job in jobs
        for key in [(job["contrast"], job["topic"], job["cell"])]
    ]
    state = {
        "actors": n,
        "articles": rows.groupby("year").article.max().add(1).to_dict(),
        "train": train,
        "cells": cells,
        "jobs": jobs,
        "z": {y: z for y, (z, _) in fits.items()},
    }
    with ProcessPoolExecutor(workers, initializer=share, initargs=(state,)) as pool:
        output = list(pool.map(replicate, range(resamples), chunksize=20))
    samples = np.array([x for x, _ in output])
    picks = pd.DataFrame([p for _, p in output], columns=list(train))
    for k, row in enumerate(results):
        row["panel"] = int((fits[row["source"]][0] != 0).sum())
        row["chosen_share"] = (picks[row["source"]] == row["version"]).mean()
        for m, suffix in enumerate(("", "_fixed")):
            values = samples[:, k, m]
            valid = values[np.isfinite(values)]
            row["invalid" + suffix] = 1 - len(valid) / resamples
            row["low" + suffix], row["high" + suffix] = (
                np.percentile(valid, [2.5, 97.5])
                if row["invalid" + suffix] <= 0.05
                else (np.nan, np.nan)
            )
            if not m:
                row["resampled_mean"] = valid.mean() if len(valid) else np.nan
    return read(pd.DataFrame(results)).drop(columns=["cell", "column", "source", "year"])


if __name__ == "__main__":
    print(run(load(), pd.read_csv(LABELS)).to_csv(index=False, float_format="%.6f"), end="")

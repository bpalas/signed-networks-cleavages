"""Strict temporal pilot. Run from repo root. Only aggregates go to stdout."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.memory import (
    LOCAL,
    add_labels,
    calibrate,
    extend,
    features,
    new_pairs,
    paired_gain,
)

from scripts.memory_audit import THESIS, TWO, ba, edges, fit, load

STARTS = (2014, 2018)


def consolidate(df, table):
    """Collapse spelling variants matched to one Chamber member before history filtering."""
    matches = table[["id", "member_id"]].drop_duplicates()
    if matches.id.duplicated().any() or matches.member_id.isna().any():
        raise ValueError("Ambiguous member match")
    mapping = matches.groupby("member_id").id.transform("min")
    aliases = pd.Series(mapping.to_numpy(), index=matches.id)
    collapsed = df.copy()
    for key in ["i", "j"]:
        collapsed[key] = collapsed[key].map(aliases).fillna(df[key]).astype(int)
    collapsed[["i", "j"]] = np.sort(collapsed[["i", "j"]].to_numpy(), axis=1)
    collapsed = collapsed[collapsed.i != collapsed.j]
    table = table.assign(id=table.id.map(aliases)).drop(columns="name").drop_duplicates()
    return collapsed, table


def affiliations(path, actors, key, df):
    """Map a local B10 table using dated evidence only, with exact actor IDs or names."""
    table = pd.read_csv(path, dtype=str)
    table = table[table.evidence.eq("fechada")].copy()
    if key == "name":
        table[key] = table[key].str.strip().str.lower()
    table["id"] = table[key].map(actors)
    table = table.dropna(subset=["id"])
    table["id"] = table.id.astype(int)
    networks = {}
    fields = ["coalition", "party", "coalition_in_government"]
    table["party"] = table.party.mask(table.party == "IND", table.pact)
    result = {}
    for year in (2015, 2017, 2019, 2021):
        day = f"{year}-10-01"
        networks[year] = df
        snapshot = table[table.day == day]
        if "member_id" in table:
            networks[year], prior = consolidate(df, table[table.day <= day])
            snapshot = prior[prior.day == day]
        if not ((snapshot.source_start <= day) & (day <= snapshot.source_end)).all():
            raise ValueError("Affiliation outside the source interval")
        if snapshot.id.duplicated().any():
            raise ValueError("Duplicate dated affiliation")
        result[year] = snapshot.set_index("id")[fields].dropna()
    return networks, result


def article_pairs(articles, records):
    """First copy only for fitting/scoring. Keep raw exposure even on skipped articles."""
    from scripts.chile_v5 import labels

    if articles.article_id.duplicated().any():
        raise ValueError("Duplicate article key")
    articles = articles.sort_values(["period", "date", "article_id"]).copy()
    articles["macro_topic"] = pd.Series(labels(articles.title), index=articles.index).replace(
        {"pensions": TWO[0], "security": TWO[1]}
    )
    articles.loc[articles.body.eq("") | articles.body.duplicated(), "macro_topic"] = "exclude"
    data = records.merge(
        articles[["article_id", "period", "macro_topic"]],
        how="left",
        on=["article_id", "period"],
        validate="m:1",
    )
    if data.macro_topic.isna().any():
        raise ValueError("Missing article or period mismatch")
    data = data[
        (data.from_type == "roster_actor")
        & (data.to_type == "roster_actor")
        & (data.from_aid != data.to_aid)
        & data.period.str[:4].astype(int).between(2014, 2025)
    ].copy()
    ids = np.union1d(data.from_aid, data.to_aid)
    data[["i", "j"]] = np.sort(
        np.searchsorted(ids, data[["from_aid", "to_aid"]].to_numpy()), axis=1
    )
    data["year"] = data.period.str[:4].astype(int)
    keys = ["year", "i", "j", "article_id", "macro_topic"]
    votes = np.sign(data.groupby(keys).sign.sum()).rename("net").reset_index()
    return votes, pd.Series(np.arange(len(ids)), index=ids.astype(int).astype(str))


def private_inputs():
    from scripts.audit_chile_corpus import scan
    from scripts.chile_v5 import HASHES, ROOT, verify

    for name in HASHES:
        verify(ROOT / name)
    records = pd.read_parquet(
        ROOT / "edges.parquet",
        columns=["article_id", "period", "from_type", "to_type", "from_aid", "to_aid", "sign"],
    )
    return article_pairs(scan({})[1], records)


def make_samples(df, n, start, inner_df=None):
    """Inner two-year split for calibration. Freeze a single full-origin axis for both topics."""
    origin = df[df.year.between(start, start + 3) & ~df.macro_topic.isin([*TWO, "exclude"])]
    if inner_df is None:
        inner_df = df
    pool = inner_df[
        inner_df.year.between(start, start + 3) & ~inner_df.macro_topic.isin([*TWO, "exclude"])
    ]
    early = pool[pool.year < start + 2]
    later = pool[pool.year >= start + 2]
    calibration = new_pairs(inner_df[inner_df.year < start + 2], edges(later), n)
    seed, early_graph = fit(edges(early), n)
    panel, graph = fit(edges(origin), n)
    history = df[df.year < start + 4]
    future = df[df.year.between(start + 4, start + 7)]
    targets = {}
    known = graph.getnnz(axis=1) > 0
    for topic in TWO:
        target = edges(future[future.macro_topic == topic])
        novel = new_pairs(history, target, n)
        targets[topic] = novel.assign(known=known[novel.i] & known[novel.j])
    for method in ("core", "extended"):
        if method == "extended":
            seed, panel = extend(seed, early_graph), extend(panel, graph)
        inner = features(calibration, seed, early_graph)
        tests = {k: (s, features(s, panel, graph)) for k, s in targets.items()}
        yield method, inner, tests


def evaluate(inner, tests, start, source, control, labels=None):
    columns = LOCAL + (["path3"] if control in ("paths", "dated") else [])
    if labels is not None:
        columns.extend(labels[start + 1].columns)
        inner = add_labels(inner, labels[start + 1])
    available = inner.sign.nunique() == 2
    if available:
        base = calibrate(inner, columns)
        augmented = calibrate(inner, [*columns, "axis"])
    for t, (topic, (novel, sample)) in enumerate(tests.items()):
        if labels is not None:
            sample = add_labels(sample, labels[start + 3])
        for remote in (False, True):
            test = sample[sample.remote] if remote else sample
            population = novel[novel.remote] if remote else novel
            candidates = len(population)
            known = int(population.known.sum())
            y = test.sign.to_numpy()
            pos, neg = (y == 1).sum(), (y == -1).sum()
            coverage = len(y) / candidates if candidates else np.nan
            row = {
                "source": source,
                "start": start,
                "end": start + 4,
                "topic": topic,
                "control": control,
                "support": "remote" if remote else "new",
                "calibration": len(inner),
                "candidates": candidates,
                "known": known,
                "coverage_known": len(y) / known if known else np.nan,
                "pairs": len(y),
                "positive": pos,
                "negative": neg,
                "coverage": coverage,
                "axis_ba": ba(test.axis.to_numpy(), y),
                "screen": "insufficient"
                if not available or min(pos, neg) < 30 or coverage < 0.5
                else "exploratory",
            }
            if available and len(y) and min(pos, neg) > 0:
                row.update(
                    paired_gain(
                        test,
                        base.probability(test),
                        augmented.probability(test),
                        seed=[846, start, t, int(remote)],
                    )
                )
            yield row


def run(df, n, source, controls, networks=None):
    for start in STARTS:
        outer, inner_df = (
            (df, df) if networks is None else (networks[start + 3], networks[start + 1])
        )
        for method, inner, tests in make_samples(outer, n, start, inner_df):
            for control, labels in controls.items():
                for row in evaluate(inner, tests, start, source, control, labels):
                    yield {"model": method, **row}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--thesis", type=Path, default=THESIS)
    parser.add_argument("--affiliations", type=Path, help="B10 actor-semester table, local only")
    parser.add_argument(
        "--v5", action="store_true", help="Use verified private v5 inputs and headline labels"
    )
    args = parser.parse_args()
    controls = {"local": None, "paths": None}
    if args.v5:
        df, actors = private_inputs()
        n = len(actors)
    else:
        df, bloc = load(args.thesis)
        n = len(bloc)
        actors = pd.concat([df.set_index(f"actor_{k}")[col] for k, col in [(1, "i"), (2, "j")]])
        actors = actors.groupby(level=0).first()
        proxy = pd.DataFrame({"bloc": bloc})
        controls["retrospective"] = dict.fromkeys([2015, 2017, 2019, 2021], proxy)
    source = "v5_titles" if args.v5 else "thesis"
    rows = list(run(df, n, source, controls))
    if args.affiliations:
        matched, dates = affiliations(args.affiliations, actors, "aid" if args.v5 else "name", df)
        rows.extend(run(df, n, source, {"dated": dates}, matched))
    print(pd.DataFrame(rows).to_csv(index=False, float_format="%.6f"), end="")


if __name__ == "__main__":
    main()

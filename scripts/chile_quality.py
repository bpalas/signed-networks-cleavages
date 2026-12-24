"""Compare same-period pilots and audit verified private inputs using only aggregate outputs."""

import argparse

import numpy as np
import pandas as pd

from scripts.c2_pairs import public
from scripts.chile_v5 import HASHES, ROOT, TOPICS, aggregate, evaluate, fit, load, unseen, verify
from scripts.topic_quality import DATA
from scripts.un_transfer import permute


def pilot(raw, votes):
    rows = []
    for year, block in votes.groupby("year"):
        panel = fit(block[block.layer == "train"])
        z = panel.z.to_numpy()
        draws = np.vstack(
            [z, permute(np.random.default_rng(8300 + year), z, panel.strata.to_numpy())]
        )
        for topic in TOPICS:
            test = block[block.layer == topic]
            for sample, pairs in [("full", test), ("new_pairs", unseen(test, raw, year))]:
                stats = evaluate(panel, pairs, draws)
                rows.append(
                    {"year": year, "topic": topic, "sample": sample, "panel": len(panel), **stats}
                )
    return pd.DataFrame(rows)


def audit_articles(articles, edges):
    keys = ["article_id", "period"]
    if (
        articles.article_id.isna().any()
        or not articles.article_id.is_unique
        or articles.period.isna().any()
    ):
        raise ValueError("Invalid article keys")
    if (
        not pd.MultiIndex.from_frame(edges[keys])
        .isin(pd.MultiIndex.from_frame(articles[keys]))
        .all()
    ):
        raise ValueError("Unmatched article or period")
    rows = []
    articles = articles[articles.period.str[:4].astype(int).between(2014, 2025)]
    for period, block in articles.groupby("period"):
        e = edges[edges.period == period]
        roster = e[
            (e.from_type == "roster_actor") & (e.to_type == "roster_actor") & e.sign.isin([-1, 1])
        ]
        missing = roster[["from_aid", "to_aid"]].isna().any(axis=1)
        loops = roster.from_aid.eq(roster.to_aid)
        signed = roster[~missing & ~loops].copy()
        signed[["i", "j"]] = np.sort(signed[["from_aid", "to_aid"]].to_numpy(), axis=1)
        grouping = signed.groupby(["article_id", "i", "j"]).sign
        rows.append(
            {
                "period": period,
                "articles": len(block),
                "no_edges": len(block) - e.article_id.nunique(),
                "no_signed_roster": len(block) - signed.article_id.nunique(),
                "records": len(e),
                "missing_ids": missing.sum(),
                "self_loops": loops.sum(),
                "signed_roster": len(signed),
                "verbatim": signed.quote_verbatim.eq(True).sum(),
                "article_pairs": grouping.ngroups,
                "mixed_pairs": (grouping.nunique() > 1).sum(),
                "ties": grouping.sum().eq(0).sum(),
            }
        )
    return pd.DataFrame(rows)


def private_audit():
    for name in HASHES:
        verify(ROOT / name)
    articles = pd.read_parquet(ROOT / "articles_text_v5.parquet", columns=["article_id", "period"])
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
    return audit_articles(articles, edges)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["thesis", "v5", "audit-v5"], default="thesis")
    mode = parser.parse_args().mode
    if mode != "thesis" and not all((ROOT / k).is_file() for k in HASHES):
        raise SystemExit("Missing private Parquet inputs. See docs/research/chile-v5.md.")
    if mode == "audit-v5":
        table = private_audit()
    elif mode == "v5":
        raw = load()
        table = pilot(raw, aggregate(raw))
    else:
        table = pilot(*public(DATA))
    print(table.to_csv(index=False, float_format="%.8f"), end="")

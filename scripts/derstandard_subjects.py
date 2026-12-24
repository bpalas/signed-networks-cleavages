"""Subject-specific divisions by semester, 2013-2021. Plan in
docs/research/derstandard-subjects.md. Only aggregates are written to docs/.

Reads the Parquet tables written by scripts/derstandard_parquet.py (branch
research/01c-derstandard). Needs duckdb.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
from signed_roles.paths import ROOT

from scripts.derstandard_persistence import shared
from scripts.derstandard_war import matched, scores
from scripts.derstandard_war_axis import advantage, precision
from scripts.un_transfer import side

WINDOWS = 17
PANEL, VOTES, DRAWS, REPEATS = 2000, 50_000, 10, 5
FIELDS = ["voter", "comment", "thread", "article", "author", "sign", "subject", "published"]


def label(k):
    return f"{2013 + k // 2}S{k % 2 + 1}"


def semester(data, k, only=""):
    """SQL for the political votes of one semester, by month of the source file."""
    year, first = 2013 + k // 2, 1 + 6 * (k % 2)

    def files(name):
        return [
            f"{data}/{name}/year={year}/month={m:02d}/part.parquet" for m in range(first, first + 6)
        ]

    return f"""
        SELECT v.Voter_Id AS voter, v.Comment_Id AS comment, c.Origin_Parent_Id AS thread,
               Article_Id AS article, c.Author_Id AS author, v.sign, section, subject, published
        FROM (SELECT Comment_Id, Voter_Id, any_value(Pos - Neg)::DOUBLE AS sign
              FROM read_parquet({files("votes")})
              WHERE Voter_Id IS NOT NULL {only} AND Comment_Id IN (
                SELECT Comment_Id FROM read_parquet({files("comments")})
                SEMI JOIN subjects USING (Article_Id))
              GROUP BY 1, 2) v
        JOIN (SELECT DISTINCT ON (Comment_Id) Comment_Id, Origin_Parent_Id, Article_Id, Author_Id
              FROM read_parquet({files("comments")}) SEMI JOIN subjects USING (Article_Id)) c
          USING (Comment_Id)
        JOIN subjects USING (Article_Id)"""


def window(data, k):
    """Training and test votes of the panel, with integer codes shared by both."""
    import duckdb

    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'; SET threads=2; SET preserve_insertion_order=false")
    con.execute(f"""
        CREATE TABLE subjects AS SELECT DISTINCT ON (Article_Id) Article_Id, Topic_1 AS section,
          coalesce(Topic_1 || ':' || coalesce(nullif(Topic_3, ''), nullif(Topic_2, '')), '') AS subject,
          "Timestamp" AS published
        FROM read_parquet('{data}/articles/*/*.parquet')
        WHERE Topic_1 IN ('inland', 'international') ORDER BY Article_Id, Topic_2, Topic_3""")
    con.execute(f"CREATE TABLE train AS {semester(data, k)}")
    con.execute(f"""
        CREATE TABLE panel AS SELECT voter FROM train GROUP BY voter
        HAVING count(*) FILTER (section = 'inland') >= 50
           AND count(*) FILTER (section = 'international') >= 50
        ORDER BY count(*) DESC, voter LIMIT {PANEL}""")
    # Release the votes of everyone else before reading the test semester.
    con.execute("CREATE TABLE kept AS SELECT * FROM train SEMI JOIN panel USING (voter)")
    con.execute("DROP TABLE train; ALTER TABLE kept RENAME TO train")
    only = "AND Voter_Id IN (SELECT voter FROM panel)"
    con.execute(f"CREATE TABLE test AS {semester(data, k + 1, only)}")
    parts = [
        con.execute(
            f"SELECT {', '.join(FIELDS)} FROM {t} SEMI JOIN panel USING (voter) ORDER BY comment, voter"
        ).df()
        for t in ("train", "test")
    ]
    con.close()
    size = len(parts[0])
    votes = pd.concat(parts, ignore_index=True)
    for name in FIELDS[:5]:
        code = pd.factorize(votes[name], sort=True)[0]
        votes[name] = np.where(code < 0, np.nan, code) if name == "author" else code
    votes["subject"] = votes.subject.astype("category")
    # An article seen in training never enters the test set.
    train, test = votes.iloc[:size], votes.iloc[size:]
    return train, test[~test.article.isin(train.article.unique())]


def eligible(train, test):
    a = train.groupby("subject", observed=True).agg(
        votes=("sign", "size"), articles=("article", "nunique")
    )
    size = test.groupby("comment").voter.transform("size")
    b = test[size >= 3].groupby("subject", observed=True)
    b = b.agg(comments=("comment", "nunique"), articles=("article", "nunique"))
    a = a[(a.votes >= VOTES) & (a.articles >= 20)].index
    b = b[(b.comments >= 500) & (b.articles >= 20)].index
    return sorted(s for s in a.intersection(b) if s)


def coherence(own, general, n, rng, size=VOTES // 2, repeats=REPEATS):
    """Agreement between halves of a subject beyond its agreement with general politics."""

    def halves(votes):
        order = rng.permutation(np.sort(votes.article.unique()))
        # Balance votes, not articles, so both halves can reach the matched size.
        count = votes.groupby("article").size().loc[order].cumsum().to_numpy()
        first = votes.article.isin(order[: np.searchsorted(count, len(votes) / 2) + 1])
        parts = votes[first], votes[~first]
        return [scores(matched(x, min(size, len(x)), rng), n) for x in parts]

    out = []
    for _ in range(repeats):
        x = np.stack([*halves(own), *halves(general)])
        x = x[:, (x != 0).all(axis=0)]
        r = abs(np.corrcoef(pd.DataFrame(x.T).rank().to_numpy().T))
        out.append((r[0, 1], r[2, 3], r[:2, 2:].mean()))
    own_r, general_r, across = np.mean(out, axis=0)
    return {
        "coherence": own_r - across,
        "own_reliability": own_r,
        "general_reliability": general_r,
        "across": across,
    }


def evaluate(job):
    data, k = job
    train, test = window(data, k)
    n = int(max(train.voter.max(), test.voter.max())) + 1
    names = eligible(train, test)
    known = set(train.author.dropna().unique())
    old = shared(train, n)
    rows, signs = [], []
    for s in names:
        rng = np.random.default_rng([101, k, *s.encode()])
        view = [x.assign(subject=np.where(x.subject == s, s, "general")) for x in (train, test)]
        own, general = (view[0][view[0].subject == t] for t in (s, "general"))
        head = {"window": label(k), "subject": s}
        row, _ = advantage(*view, s, n, rng, known, VOTES, DRAWS)
        rows.append(
            {
                **head,
                **row,
                "negative": (own.sign < 0).mean(),
                "panel": n,
                **coherence(own, general, n, rng),
            }
        )
        camps = {
            t: side(scores(matched(x, VOTES, rng), n))
            for t, x in (("own", own), ("general", general))
        }
        held = view[1][view[1].subject == s]
        signs += [
            {**head, **r} for r in precision(held, camps, old, rng, 200) if r["scope"] == "new"
        ]
    return rows, signs


def spearman(x, y):
    return np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1]


def anticipation(rows, column, rng, reps=2000):
    """Rank correlation with later advantage, resampling whole subjects."""
    groups = [g[[column, "advantage"]].to_numpy() for _, g in rows.groupby("subject")]
    boot = [
        spearman(
            *np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))]).T
        )
        for _ in range(reps)
    ]
    low, high = np.percentile(boot, [2.5, 97.5])
    return spearman(rows[column], rows.advantage), low, high


def summarise(rows, rng):
    strong = rows[(rows.advantage >= 0.10) & (rows.low > 0.05)]
    years = strong.window.str[:4].nunique()
    out = {
        "cases": len(rows),
        "subjects": rows.subject.nunique(),
        "strong": len(strong),
        "strong_subjects": strong.subject.nunique(),
        "strong_years": years,
        "repeats": strong.subject.nunique() >= 3 and years >= 3,
        "median_advantage": rows.advantage.median(),
    }
    for name in ("coherence", "negative"):
        value = anticipation(rows, name, rng)
        out.update(zip((name + "_rho", name + "_low", name + "_high"), value, strict=True))
    out["anticipated"] = out["coherence_rho"] >= 0.3 and out["coherence_low"] > 0
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/interim/derstandard"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    rows, signs = [], []
    with ProcessPoolExecutor(args.workers, max_tasks_per_child=1) as pool:
        jobs = {pool.submit(evaluate, (args.data, k)): k for k in range(WINDOWS)}
        for job in as_completed(jobs):
            a, b = job.result()
            rows += a
            signs += b
            print(label(jobs[job]), len(a), flush=True)
    rows = pd.DataFrame(rows).sort_values(["window", "subject"], ignore_index=True)
    signs = pd.DataFrame(signs).sort_values(["window", "subject", "camps"], ignore_index=True)
    summary = pd.DataFrame([summarise(rows, np.random.default_rng(102))])
    docs = ROOT / "docs" / "research"
    for name, frame in (("", rows), ("-precision", signs), ("-summary", summary)):
        frame.to_csv(docs / f"derstandard-subjects{name}.csv", index=False, float_format="%.6f")
    print(summary.T.to_string())

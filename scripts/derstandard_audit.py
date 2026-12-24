"""Quality and coverage audit of the converted DerStandard tables. Aggregates only."""

from pathlib import Path

import duckdb
import pandas as pd

DATA = Path("data/interim/derstandard")
DOCS = Path("docs/research/experiments/01c-derstandard")

QUERY = """
WITH v AS (SELECT * FROM read_parquet('{data}/votes/year={year}/month={month}/part.parquet')),
c AS (SELECT * FROM read_parquet('{data}/comments/year={year}/month={month}/part.parquet')),
a AS (SELECT DISTINCT Article_Id, Topic_1, Timestamp AS published
      FROM read_parquet('{data}/articles/*/part.parquet')),
one AS (SELECT DISTINCT ON (Comment_Id) * FROM c),
pair AS (SELECT Comment_Id, Voter_Id, count(*) n, count(DISTINCT Pos - Neg) signs
         FROM v WHERE Voter_Id IS NOT NULL GROUP BY ALL),
j AS (SELECT v.*, one.Comment_Id IS NOT NULL AS has_comment, a.Article_Id IS NOT NULL AS has_article,
             a.Topic_1 FROM v LEFT JOIN one USING (Comment_Id) LEFT JOIN a USING (Article_Id))
SELECT
  (SELECT count(*) FROM v) AS votes,
  (SELECT count(*) FILTER (Voter_Id IS NULL) FROM v) AS votes_without_voter,
  (SELECT count(*) FILTER (Author_Id IS NULL) FROM v) AS votes_without_author,
  (SELECT count(*) FILTER (Pos + Neg <> 1 OR Pos IS NULL OR Neg IS NULL) FROM v) AS invalid_votes,
  (SELECT count(*) FILTER (Voter_Id = Author_Id) FROM v) AS self_votes,
  (SELECT count(*) FILTER (Pos = 1) / count(*) FROM v) AS positive_share,
  (SELECT coalesce(sum(n - 1), 0) FROM pair) AS repeated_voter_comment,
  (SELECT count(*) FILTER (signs > 1) FROM pair) AS contradictory_voter_comment,
  (SELECT count(DISTINCT Voter_Id) FROM v) AS voters,
  (SELECT count(*) FILTER (NOT has_comment) FROM j) AS votes_without_comment,
  (SELECT count(*) FILTER (has_comment AND NOT has_article) FROM j) AS votes_without_article,
  (SELECT count(*) FROM c) AS comments,
  (SELECT count(*) - count(DISTINCT Comment_Id) FROM c) AS repeated_comments,
  (SELECT count(*) FILTER (Author_Id IS NULL) FROM c) AS comments_without_author,
  (SELECT count(*) FILTER (year(to_timestamp(Timestamp)::TIMESTAMP) <> {year}
          OR month(to_timestamp(Timestamp)::TIMESTAMP) <> {month_number}) FROM one)
      AS comments_outside_file_month,
  (SELECT strftime(min(to_timestamp(Timestamp)), '%Y-%m-%d') FROM one) AS first_comment,
  (SELECT strftime(max(to_timestamp(Timestamp)), '%Y-%m-%d') FROM one) AS last_comment,
  (SELECT count(*) FILTER (one.Timestamp < a.published) FROM one JOIN a USING (Article_Id))
      AS comments_before_article
"""


def audit():
    con = duckdb.connect()
    con.execute("SET TimeZone='Europe/Vienna'; SET memory_limit='5GB'")
    rows = []
    for year in range(2013, 2023):
        for number in range(1, 13):
            month = f"{number:02d}"
            query = QUERY.format(data=DATA, year=year, month=month, month_number=number)
            row = con.execute(query).df()
            rows.append(row.assign(year=year, month=number))
        print(year, flush=True)
    out = pd.concat(rows, ignore_index=True)
    return out[["year", "month", *[c for c in out.columns if c not in ("year", "month")]]]


if __name__ == "__main__":
    DOCS.mkdir(parents=True, exist_ok=True)
    table = audit()
    table.to_csv(DOCS / "audit.csv", index=False, float_format="%.6f")
    print(table.select_dtypes("number").drop(columns=["year", "month"]).sum().to_string())

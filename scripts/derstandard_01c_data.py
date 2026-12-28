"""Compact comment cohorts for experiment 01c, one folder per month of the comment timestamp.

Months are counted from January 2013 in Vienna time. Everything stays under data/interim.
"""

from pathlib import Path

import numpy as np

DATA = Path("data/interim/derstandard")
OUT = DATA / "01c"
TOPICS = ["inland", "international", "panorama", "wirtschaft", "sport", "web"]
MONTHS = 120
ARRAYS = {
    "offset": "i8",
    "article": "i4",
    "author": "i4",
    "topic": "i1",
    "first": "i2",
    "voter": "i4",
    "sign": "i1",
}
SUFFIX = {"i8": "i64", "i4": "i32", "i1": "i8", "i2": "i16"}


def path(folder, month, name):
    return folder / f"{month:03d}" / f"{name}.{SUFFIX[ARRAYS[name]]}"


def read(folder, month, name):
    return np.fromfile(path(folder, month, name), ARRAYS[name])


def connect():
    import duckdb  # only the export needs it, the tests do not

    con = duckdb.connect()
    OUT.mkdir(parents=True, exist_ok=True)
    con.execute("SET memory_limit='5GB'; SET TimeZone='Europe/Vienna'")
    con.execute(f"SET temp_directory='{OUT / 'spill'}'; SET preserve_insertion_order=false")
    return con


def sources():
    """Source files as (year, month), in the order of the dataset."""
    return [(y, m) for y in range(2013, 2023) for m in range(1, 13)]


def prepare(con):
    """Global actor and article codes, shared by every month."""
    index = "(year(to_timestamp(Timestamp)) - 2013) * 12 + month(to_timestamp(Timestamp)) - 1"
    con.execute(f"""
        CREATE TABLE actors AS SELECT id, (row_number() OVER (ORDER BY id) - 1)::INTEGER AS code
        FROM (SELECT Voter_Id AS id FROM read_parquet('{DATA}/votes/*/*/*.parquet')
              UNION SELECT Author_Id FROM read_parquet('{DATA}/votes/*/*/*.parquet'))
        WHERE id IS NOT NULL""")
    con.execute(f"""
        CREATE TABLE articles AS
        WITH seen AS (SELECT Article_Id, greatest(min({index}), 0) AS first
                      FROM read_parquet('{DATA}/comments/*/*/*.parquet') GROUP BY 1),
        topics AS (SELECT Article_Id, min(Topic_1) AS Topic_1
                   FROM read_parquet('{DATA}/articles/*/part.parquet') GROUP BY 1)
        SELECT Article_Id, (row_number() OVER (ORDER BY Article_Id) - 1)::INTEGER AS code,
               least(first, {MONTHS}) AS first,
               coalesce(list_position({TOPICS}, Topic_1) - 1, -1) AS topic
        FROM seen LEFT JOIN topics USING (Article_Id)""")


def stage(con, year, month):
    """Votes of one source file with their comment, split later by comment month."""
    part = f"year={year}/month={month:02d}/part.parquet"
    index = "(year(to_timestamp(c.Timestamp)) - 2013) * 12 + month(to_timestamp(c.Timestamp)) - 1"
    con.execute(f"""
        COPY (
          WITH c AS (SELECT DISTINCT ON (Comment_Id) Comment_Id, Author_Id, Timestamp, Article_Id
                     FROM read_parquet('{DATA}/comments/{part}'))
          SELECT least(greatest({index}, 0), {MONTHS}) AS cohort, c.Comment_Id AS comment,
                 v.code AS voter, coalesce(w.code, -1) AS author, (p.Pos - p.Neg)::TINYINT AS sign,
                 a.code AS article, a.topic::TINYINT AS topic, a.first::SMALLINT AS first
          FROM read_parquet('{DATA}/votes/{part}') p
          JOIN c USING (Comment_Id)
          JOIN articles a USING (Article_Id)
          JOIN actors v ON v.id = p.Voter_Id
          LEFT JOIN actors w ON w.id = c.Author_Id
        ) TO '{OUT}/rows' (FORMAT parquet, PARTITION_BY (cohort), APPEND,
                           FILENAME_PATTERN 'src{year}{month:02d}_{{uuid}}')""")


def arrays(con, month):
    """Binary arrays of one cohort month, votes grouped by comment."""
    files = f"{OUT}/rows/cohort={month}/*.parquet"
    rows = con.execute(f"""
        SELECT comment, voter, any_value(author) AS author, any_value(sign) AS sign,
               any_value(article) AS article, any_value(topic) AS topic, any_value(first) AS first
        FROM read_parquet('{files}') GROUP BY comment, voter ORDER BY comment, voter
    """).fetchnumpy()
    comment = rows["comment"]
    start = np.flatnonzero(np.r_[True, comment[1:] != comment[:-1]])
    out = {
        "offset": np.r_[start, len(comment)],
        **{k: rows[k][start] for k in ("article", "author", "topic", "first")},
        "voter": rows["voter"],
        "sign": rows["sign"],
    }
    (OUT / f"{month:03d}").mkdir(parents=True, exist_ok=True)
    for name, x in out.items():
        np.asarray(x).astype(ARRAYS[name]).tofile(path(OUT, month, name))


def export():
    done = OUT / "done"
    if done.exists():
        return
    if (OUT / "rows").exists():
        raise SystemExit(f"Partial export, delete {OUT} and run again")
    con = connect()
    prepare(con)
    for year, month in sources():
        stage(con, year, month)
        if month == 12:
            print(year, flush=True)
    for month in range(MONTHS):
        arrays(con, month)
    done.write_text("ok")


if __name__ == "__main__":
    export()

"""Convert the DerStandard TSV tables to Parquet partitioned by year and month.

One table is streamed out of the zip, converted by DuckDB and removed before the next one,
so memory and temporary disk stay bounded. Schema and transformations are documented in
docs/research/experiments/01c-derstandard/data.md. Output stays under data/, outside Git.
"""

import argparse
import re
import shutil
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import duckdb

from scripts.fetch_derstandard import NAME, ROOT, download

OUT = Path("data/interim/derstandard")
# Columns keep their source names and identifiers stay as the original strings.
SCHEMAS = {
    "votes": {
        "Comment_Id": "VARCHAR",
        "Voter_Id": "VARCHAR",
        "Author_Id": "VARCHAR",
        "Pos": "TINYINT",
        "Neg": "TINYINT",
    },
    "comments": {
        "Comment_Id": "VARCHAR",
        "Author_Id": "VARCHAR",
        "Is_Reply": "TINYINT",
        "Parent_Id": "VARCHAR",
        "Thread_Level": "INTEGER",
        "Origin_Parent_Id": "VARCHAR",
        "Timestamp": "BIGINT",
        "Article_Id": "BIGINT",
        "Votes_Pos": "INTEGER",
        "Votes_Neg": "INTEGER",
    },
    "articles": {
        "Article_Id": "BIGINT",
        "Topic_1": "VARCHAR",
        "Topic_2": "VARCHAR",
        "Topic_3": "VARCHAR",
        "Topic_Labels": "VARCHAR",
        "Timestamp": "BIGINT",
    },
}


def target(member):
    """(table, year, month or None) for a zip member, None for anything else."""
    m = re.search(r"/(votes|comments)_files/\1_file_(\d\d)_(\d\d)\.tsv$", member)
    if m:
        return m[1], 2000 + int(m[3]), int(m[2])
    m = re.search(r"/articles_files/articles_file_(\d\d)\.tsv$", member)
    return ("articles", 2000 + int(m[1]), None) if m else None


def destination(out, table, year, month):
    folder = out / table / f"year={year}"
    return (folder if month is None else folder / f"month={month:02d}") / "part.parquet"


def quoted(path):
    return "'" + str(path).replace("'", "''") + "'"


def write(source, dest, table):
    """Convert one TSV file. A header that differs from the schema is an error."""
    schema = SCHEMAS[table]
    with open(source, encoding="utf-8") as f:
        header = f.readline().rstrip("\r\n").split("\t")
    if header != list(schema):
        raise ValueError(f"Unexpected columns in {table}: {header}")
    columns = ", ".join(f"'{k}': '{v}'" for k, v in schema.items())
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(".tmp")
    con = duckdb.connect()
    con.execute("SET threads=2; SET memory_limit='2GB'; SET preserve_insertion_order=true")
    con.execute(
        f"COPY (SELECT * FROM read_csv({quoted(source)}, delim='\t', header=true, quote='', "
        f"escape='', nullstr='NA', auto_detect=false, columns={{{columns}}})) "
        f"TO {quoted(part)} (FORMAT parquet, COMPRESSION zstd, ROW_GROUP_SIZE 500000)"
    )
    con.close()
    part.replace(dest)


def convert(job):
    archive, member, out = job
    table, year, month = target(member)
    dest = destination(out, table, year, month)
    if dest.exists():
        return
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        source = Path(tmp) / "table.tsv"
        with zipfile.ZipFile(archive) as z, z.open(member) as src, source.open("wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 22)
        write(source, dest, table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    archive = ROOT / NAME
    if not archive.exists():
        download()
    with zipfile.ZipFile(archive) as z:
        members = [m for m in z.namelist() if target(m)]
    free = shutil.disk_usage(ROOT).free / 1e9
    if free < 40:
        raise SystemExit(f"Only {free:.0f} GB free, 40 GB needed")
    with ProcessPoolExecutor(args.workers) as pool:
        for i, _ in enumerate(pool.map(convert, [(archive, m, OUT) for m in members]), 1):
            if i % 30 == 0 or i == len(members):
                print(f"{i}/{len(members)}", flush=True)

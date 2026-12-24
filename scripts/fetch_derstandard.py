"""Download the public DerStandard forum dataset (CC BY 4.0) and check its SHA-256.

The zip (6.5 GB) can be read without extracting it, see `table`. Use --extract for
plain TSV files (29 GB). An interrupted download resumes on the next run.
Original source: https://doi.org/10.82201/RVQGUG
"""

import argparse
import hashlib
import shutil
import zipfile
from http.client import IncompleteRead
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import pandas as pd

ROOT = Path("data/raw/derstandard")
NAME = "derstandard_dataset.zip"
REV = "178bfe5f10336cc9039b8ec5106b8f7f262fa886"
SIZE = 6497114655
SHA256 = "812d82247230b5a907f203ee5ada8b8ffad498ff340980b1b64b3bb05a1b1d07"
URL = f"https://huggingface.co/datasets/bpalacios/derstandard-dataset/resolve/{REV}/{NAME}"


def verify(path):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA256:
            raise ValueError(f"Unexpected checksum, delete {path} and run again")


def download():
    dest = ROOT / NAME
    if dest.exists():
        verify(dest)
        return dest
    ROOT.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(".part")
    done = part.stat().st_size if part.exists() else 0
    if done < SIZE:
        req = Request(URL, headers={"Range": f"bytes={done}-"} if done else {})
        # A server that ignores Range answers 200 with the whole file.
        with (
            urlopen(req, timeout=120) as src,
            part.open("ab" if src.status == 206 else "wb") as out,
        ):
            shutil.copyfileobj(src, out, 1 << 20)
        if part.stat().st_size < SIZE:
            raise URLError("Connection closed early")
    verify(part)
    part.replace(dest)
    return dest


def extract():
    with zipfile.ZipFile(ROOT / NAME) as z:
        z.extractall(ROOT)


def table(name, **kwargs):
    """Read one table from the zip, for example table("votes_files/votes_file_01_19.tsv")."""
    with zipfile.ZipFile(ROOT / NAME) as z, z.open(f"derstandard_dataset/{name}") as f:
        return pd.read_csv(f, sep="\t", **kwargs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="also write the TSV files (29 GB)")
    args = parser.parse_args()
    try:
        print(download())
    except HTTPError as error:
        raise SystemExit(f"Hugging Face returned HTTP {error.code}") from None
    except (URLError, IncompleteRead, TimeoutError, ConnectionError):
        raise SystemExit("Download interrupted, run again to resume") from None
    if args.extract:
        extract()

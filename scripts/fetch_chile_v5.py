"""Download the two private Parquet files without logging credentials or redirect URLs."""

import os
import shutil
import tempfile
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from scripts.chile_v5 import HASHES, REV, ROOT, verify


def download():
    ROOT.mkdir(parents=True, exist_ok=True, mode=0o700)
    for name in HASHES:
        dest = ROOT / name
        if dest.exists():
            verify(dest)
            continue
        url = f"https://huggingface.co/datasets/bpalacios/red-v5-chile/resolve/{REV}/{name}"
        req = Request(url)
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["HF_TOKEN"])
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            local = Path(folder) / name
            with urlopen(req, timeout=120) as src, local.open("xb") as out:
                shutil.copyfileobj(src, out)
            local.chmod(0o600)
            verify(local)
            local.replace(dest)


if __name__ == "__main__":
    try:
        download()
    except HTTPError as error:
        raise SystemExit(f"Hugging Face returned HTTP {error.code}") from None
    except URLError:
        raise SystemExit("Download failed") from None

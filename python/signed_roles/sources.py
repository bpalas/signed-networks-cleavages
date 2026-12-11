from __future__ import annotations

import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from signed_roles.paths import DATA_RAW

USER_AGENT = "signed-roles-research/0.1"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url: str, domain: str, filename: str, license_note: str) -> Path:
    """Download once into data/raw/<domain>/ and record provenance next to the file."""
    directory = DATA_RAW / domain
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / filename
    record_path = directory / f"{filename}.source.json"
    if target.exists() and record_path.exists():
        return target
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=120) as response:
        target.write_bytes(response.read())
    record = {
        "url": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "sha256": sha256(target),
        "bytes": target.stat().st_size,
        "license": license_note,
    }
    record_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return target

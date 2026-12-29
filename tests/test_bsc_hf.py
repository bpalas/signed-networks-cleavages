import hashlib
import sys
from io import BytesIO
from types import SimpleNamespace

import pytest

from scripts import bsc_hf


def example():
    return {
        "files": [
            {
                "directoryLabel": "sub",
                "dataFile": {
                    "id": 1,
                    "filename": "a.csv",
                    "filesize": 3,
                    "checksum": {"type": "SHA-256", "value": hashlib.sha256(b"abc").hexdigest()},
                },
            }
        ]
    }


def test_manifest_blocks_restricted_and_escaping_files():
    for entry in [
        {"restricted": True},
        {"directoryLabel": "../escape"},
        {"directoryLabel": "/etc"},
    ]:
        data = example()
        data["files"][0].update(entry)
        with pytest.raises(ValueError):
            bsc_hf.manifest(data)


def test_download_checks_content_and_skips_verified(tmp_path, monkeypatch):
    rec = bsc_hf.manifest(example())[0]
    monkeypatch.setattr(bsc_hf, "urlopen", lambda *a, **k: BytesIO(b"bad"))
    with pytest.raises(ValueError):
        bsc_hf.download(rec, tmp_path)
    assert not (tmp_path / rec["file"]).exists()
    monkeypatch.setattr(bsc_hf, "urlopen", lambda *a, **k: BytesIO(b"abc"))
    bsc_hf.download(rec, tmp_path)
    monkeypatch.setattr(bsc_hf, "urlopen", None)
    bsc_hf.download(rec, tmp_path)
    assert (tmp_path / rec["file"]).read_bytes() == b"abc"


def test_only_private_new_repo(tmp_path, monkeypatch):
    for name in ("README.md", "dataverse.json", "manifest.json"):
        (tmp_path / name).write_text("a")
    calls = []

    class MockApi:
        def create_repo(self, **kwargs):
            assert kwargs["private"] and not kwargs["exist_ok"]

        def repo_info(self, **kwargs):
            return SimpleNamespace(private=True)

        def upload_folder(self, **kwargs):
            calls.append(kwargs["repo_id"])

        def list_repo_tree(self, **kwargs):
            return [SimpleNamespace(path=p.name, size=1) for p in tmp_path.iterdir()]

    monkeypatch.setitem(sys.modules, "huggingface_hub", SimpleNamespace(HfApi=MockApi))
    bsc_hf.upload(tmp_path, [], "user/test")
    assert calls == ["user/test"]
    (tmp_path / "extra").touch()
    with pytest.raises(ValueError):
        bsc_hf.upload(tmp_path, [], "user/test")


def test_notebook_embeds_current_script_without_saved_output():
    import json
    from pathlib import Path

    path = Path(bsc_hf.__file__)
    notebook = path.parents[1] / "notebooks/Dataverse_BSC_a_Hugging_Face.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    assert all(not c.get("outputs") for c in cells)
    assert "".join(cells[1]["source"]) == "%%writefile bsc_hf.py\n" + path.read_text(
        encoding="utf-8"
    )


@pytest.mark.parametrize("flags", [["--version", "1.0"], ["--rights-confirmed"]])
def test_upload_requires_both_version_and_rights_before_network(flags, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["bsc_hf", "--upload", "demo", *flags])
    monkeypatch.setattr(bsc_hf, "urlopen", None)
    with pytest.raises(SystemExit, match="2"):
        bsc_hf.main()


def test_version_drift_prevents_any_download_or_upload(monkeypatch):
    monkeypatch.setattr(
        sys, "argv", ["bsc_hf", "--upload", "demo", "--version", "1.0", "--rights-confirmed"]
    )
    result = b'{"data":{"versionNumber":1,"versionMinorNumber":1}}'
    monkeypatch.setattr(bsc_hf, "urlopen", lambda *args, **kwargs: BytesIO(result))
    with pytest.raises(SystemExit, match="2"):
        bsc_hf.main()

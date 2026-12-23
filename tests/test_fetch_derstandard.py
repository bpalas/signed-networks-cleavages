import hashlib
import io
import zipfile

import pytest

from scripts import fetch_derstandard as fetch


class Response(io.BytesIO):
    status = 200


@pytest.fixture
def payload(tmp_path, monkeypatch):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("derstandard_dataset/votes_files/v.tsv", "Comment_Id\tPos\nab\t1\n")
    data = buffer.getvalue()
    monkeypatch.setattr(fetch, "ROOT", tmp_path / "raw")
    monkeypatch.setattr(fetch, "SIZE", len(data))
    monkeypatch.setattr(fetch, "SHA256", hashlib.sha256(data).hexdigest())
    return data


def serve(monkeypatch, data, ranges=True):
    seen = []

    def urlopen(req, timeout):
        header = req.get_header("Range")
        seen.append(header)
        start = int(header[6:-1]) if header and ranges else 0
        response = Response(data[start:])
        response.status = 206 if header and ranges else 200
        return response

    monkeypatch.setattr(fetch, "urlopen", urlopen)
    return seen


def test_download_read_and_extract(payload, monkeypatch):
    seen = serve(monkeypatch, payload)
    assert fetch.download().read_bytes() == payload
    fetch.download()
    assert seen == [None]
    assert fetch.table("votes_files/v.tsv").Pos.tolist() == [1]
    fetch.extract()
    assert (fetch.ROOT / "derstandard_dataset/votes_files/v.tsv").exists()


@pytest.mark.parametrize("ranges", [True, False])
def test_resume(payload, monkeypatch, ranges):
    fetch.ROOT.mkdir()
    (fetch.ROOT / "derstandard_dataset.part").write_bytes(payload[:20])
    seen = serve(monkeypatch, payload, ranges)
    assert fetch.download().read_bytes() == payload
    assert seen == ["bytes=20-"]


def test_rejects_other_content(payload, monkeypatch):
    serve(monkeypatch, bytes(len(payload)))
    with pytest.raises(ValueError, match="checksum"):
        fetch.download()
    assert not (fetch.ROOT / fetch.NAME).exists()

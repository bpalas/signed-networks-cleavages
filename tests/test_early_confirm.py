import json

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("sklearn")

from scripts import early_confirm


def rows(score):
    share = np.tile([0.1, 0.1, 0.6, 0.9], 2)
    code, draw = np.tile([0, 1, 0, 1], 2), np.repeat([0, 1], 4)
    return pd.DataFrame({"share": share, "code": code, "draw": draw, "score": score})


def test_a_high_score_marks_the_items_that_cut_across_the_axis():
    weight = np.ones((3, 2))
    good = early_confirm.crossing(rows(np.tile([3, 2, 1, 0], 2)), "score", weight)
    np.testing.assert_allclose(good, 1)
    bad = early_confirm.crossing(rows(np.tile([0, 1, 2, 3], 2)), "score", weight)
    np.testing.assert_allclose(bad, 0)


def test_the_reserve_stays_closed_when_the_protocol_changes(tmp_path, monkeypatch):
    seal = tmp_path / "seal.json"
    seal.write_text(json.dumps({"sha256": {"protocol.md": "other"}}))
    monkeypatch.setattr(early_confirm, "SEAL", seal)
    monkeypatch.setattr(early_confirm, "load", lambda *_: pytest.fail("opened"))
    with pytest.raises(SystemExit, match="changed after the seal"):
        early_confirm.main("confirm")


def test_the_reserve_opens_only_once(tmp_path, monkeypatch):
    seal = tmp_path / "seal.json"
    seal.write_text(json.dumps({"sha256": early_confirm.digest()}))
    (tmp_path / "confirm-tests.csv").touch()
    monkeypatch.setattr(early_confirm, "SEAL", seal)
    monkeypatch.setattr(early_confirm, "OUT", tmp_path)
    monkeypatch.setattr(early_confirm, "load", lambda *_: pytest.fail("opened"))
    with pytest.raises(SystemExit, match="already opened"):
        early_confirm.main("confirm")

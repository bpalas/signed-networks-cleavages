import json

import pytest

from scripts import edge_topic_experiments as ex

SETTINGS = {"limit": 5000, "fit_size": 30000, "seed": 42, "device": "cuda"}


@pytest.fixture(autouse=True)
def folders(tmp_path, monkeypatch):
    monkeypatch.setattr(ex, "WORK", tmp_path / "work")
    monkeypatch.setattr(ex, "RUNS", tmp_path / "runs")


@pytest.mark.parametrize("key, value", [("seed", 7), ("limit", 0), ("device", "cpu")])
def test_stage_refuses_other_settings(key, value):
    ex.check_stage("pilot", SETTINGS)
    ex.check_stage("pilot", SETTINGS)
    with pytest.raises(SystemExit):
        ex.check_stage("pilot", {**SETTINGS, key: value})
    ex.check_stage("other", {**SETTINGS, key: value})


def test_settings_recovered_from_finished_runs():
    run = ex.RUNS / "pilot-B"
    run.mkdir(parents=True)
    (run / "metrics.json").write_text(json.dumps({"stage": "pilot", **SETTINGS}))
    with pytest.raises(SystemExit):
        ex.check_stage("pilot", {**SETTINGS, "device": "cpu"})
    ex.check_stage("pilot", SETTINGS)


def test_stage_file_without_device_still_checks_the_rest():
    path = ex.WORK / "pilot" / "stage.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({k: v for k, v in SETTINGS.items() if k != "device"}))
    with pytest.raises(SystemExit):
        ex.check_stage("pilot", {**SETTINGS, "seed": 7})
    ex.check_stage("pilot", SETTINGS)

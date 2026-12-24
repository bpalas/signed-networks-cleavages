import pytest

from scripts import edge_topic_experiments as experiments


def test_stage_with_caches_and_no_recorded_settings_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(experiments, "WORK", tmp_path / "work")
    monkeypatch.setattr(experiments, "RUNS", tmp_path / "runs")
    folder = tmp_path / "work" / "old"
    folder.mkdir(parents=True)
    (folder / "documents.parquet").touch()
    with pytest.raises(SystemExit, match="unrecorded settings"):
        experiments.check_stage("old", {"limit": 0})
    experiments.check_stage("new", {"limit": 0})
    experiments.check_stage("new", {"limit": 0})

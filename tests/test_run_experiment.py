import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "run_experiment.py"


def run(config, *extra):
    return subprocess.run([sys.executable, str(RUNNER), str(config), *extra], cwd=ROOT,
                          capture_output=True, text=True, check=False)


def test_run_writes_provenance_and_expands_output(tmp_path):
    script = tmp_path / "touch.py"
    script.write_text("import sys, pathlib; pathlib.Path(sys.argv[1]).write_text('ok')\n")
    out = tmp_path / "out"
    config = tmp_path / "exp.yaml"
    config.write_text(yaml.safe_dump({
        "name": "toy", "output": str(out),
        "steps": [{"parallel": [{"python": str(script), "args": ["{output}/a.txt"], "name": "a"},
                                {"python": str(script), "args": ["{output}/b.txt"], "name": "b"}]}],
    }))
    result = run(config)
    assert result.returncode == 0, result.stdout + result.stderr
    assert (out / "a.txt").read_text() == "ok" and (out / "b.txt").exists()
    record = json.loads((out / "run.json").read_text())
    assert record["experiment"] == "toy" and len(record["commit"]) == 40
    assert [s["returncode"] for s in record["steps"]] == [0, 0]


def test_dry_run_expands_julia_inputs(tmp_path):
    config = tmp_path / "exp.yaml"
    config.write_text(yaml.safe_dump({
        "name": "toy", "output": str(tmp_path / "out"),
        "steps": [{"julia": "julia/cleavage_search.jl", "out": "x.csv", "inputs": ["tests/parity/graphs/*"]}],
    }))
    result = run(config, "--dry-run")
    assert result.returncode == 0, result.stderr
    assert "tests/parity/graphs/" in result.stdout
    assert not (tmp_path / "out" / "run.json").exists()


def test_failed_step_stops_the_run(tmp_path):
    script = tmp_path / "fail.py"
    script.write_text("raise SystemExit(3)\n")
    config = tmp_path / "exp.yaml"
    config.write_text(yaml.safe_dump({"name": "toy", "output": str(tmp_path / "out"),
                                      "steps": [{"python": str(script)}]}))
    result = run(config)
    assert result.returncode != 0
    assert not (tmp_path / "out" / "run.json").exists()

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_INTERIM = ROOT / "data" / "interim"
DATA_PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
CONFIGS = ROOT / "configs"
JULIA_PROJECT = ROOT / "julia" / "SignedRoles"
JULIA_ENTRY = ROOT / "julia" / "run_batch.jl"

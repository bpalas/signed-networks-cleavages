# signed-networks-cleavages

Cross-domain study of conflict structure in signed networks: a dominant axis,
organizer/object node roles, alignment of substructures with the axis, and its
persistence over time, each tested against maximum-entropy signed null models.

Target: PLOS Complex Systems, special issue COMPLEX NETWORKS 2026
(submission deadline 2027-03-19). Spun off from the MSc thesis
`tesis-msc-datascience` (Chilean elite case).

## Architecture

Python orchestrates, Julia computes. They only exchange Arrow files
(contract in [`shared/schema.md`](shared/schema.md)).

```
Python: builders -> <id>.edges.arrow + manifest.json
Julia:  run_batch.jl reads the manifest, runs every task in one process (threaded)
Python: reads results.arrow, aggregates, tests against nulls, plots
```

| Path | Content |
|---|---|
| `python/signed_roles/` | Network format, manifests, Julia runner, builders |
| `julia/SignedRoles/` | Julia package: network loading, ops registry, batch runner |
| `julia/run_batch.jl` | Entry point: `manifest.json` -> `results.arrow` |
| `shared/schema.md` | Data contract |
| `tests/` | Python tests, including a Python -> Julia round trip |
| `tests/parity/` | Reference outputs from the thesis code for ported methods |
| `configs/` | One YAML per experiment |
| `docs/` | Dataset catalog and build priorities |

Adding a computation means adding a function to `OPS` in
`julia/SignedRoles/src/ops.jl`. Every method ported from the thesis must match
its Python reference in `tests/parity/` before it produces results.

## Setup

Runs in WSL2 (Ubuntu) or Linux. On Windows, Smart App Control blocks the
unsigned DLLs Julia compiles, so the repo lives inside WSL
(`~/projects/signed-networks-cleavages`).

```bash
curl -fsSL https://install.julialang.org | sh
sudo apt install -y python3-venv
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
julia --project=julia/SignedRoles -e "using Pkg; Pkg.instantiate()"
```

```bash
.venv/bin/python -m pytest
julia --project=julia/SignedRoles -e "using Pkg; Pkg.test()"
```

# signed-networks-cleavages

How common are cleavages outside politics? A cleavage is a latent bipartition
of a signed network: positive ties inside two camps, negative ties across them,
beyond what a maximum-entropy signed null with the same topology produces. The
repo builds signed networks from many domains, tests each against its null and
ranks them by cleavage strength, with politics as the positive control.

Target: PLOS Complex Systems, special issue COMPLEX NETWORKS 2026
(submission deadline 2027-03-19). Spun off from the MSc thesis
`tesis-msc-datascience` (Chilean elite case).

## Pipeline

```
sources ──fetch──> data/raw ──builders──> data/processed/<domain>/<id>.edges.arrow
                                                   │
                         Julia (SignedRoles): statistics on A and on SCM-FT null samples
                                                   │
                         Python: clauses, levels, ranking ──> results/<experiment>/
```

Python orchestrates, Julia computes; they only exchange Arrow files (contract
in [`shared/schema.md`](shared/schema.md)). Every experiment is a YAML file in
`configs/experiments/`, run with

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-search.yaml
```

which writes the outputs and a `run.json` (commit, dirty flag, config, commands,
timings) to the experiment's `output` folder. `--dry-run` prints the commands.

| Experiment | What it does |
|---|---|
| `build-data` | Download sources and build every network |
| `cleavage-search` | Four-clause search and ranking over politics, small groups, online, biology, finance |
| `new-domains` | Games, yeast genetics, brain and climate networks with their factor nulls |

## Method

| Piece | Where | Doc |
|---|---|---|
| SCM-FT signed null and its power (free edges) | `julia/SignedRoles/src/null.jl`, `scan.jl` | `docs/null-power.md` |
| Axis count against the null | `julia/axis_count.jl` | `docs/power-and-axes.md` |
| Cleavage clauses: axis, camps, symmetry, extent | `julia/SignedRoles/src/cleavage.jl`, `scripts/cleavage_search.py` | `docs/cleavage-search.md` |
| Axis shape descriptors | `cleavage.jl` (`cleavage_profile`) | `docs/cleavage-profile.md` |
| Triangle balance excess | `julia/SignedRoles/src/triangles.jl` | `docs/predict-cleavage.md` |
| Factor null for correlation networks | `python/signed_roles/correlation_null.py` | `docs/correlation-null.md` |
| Node roles (organizer, disputed, ...) | `OPS` registry, `julia/run_batch.jl` | `docs/validation-roles.md` |

Network-level analyses are thin scripts in `julia/` over package functions;
node-level role outputs go through the `OPS` registry and the manifest runner
(`python/signed_roles/runner.py`). Methods ported from the thesis must match
`tests/parity/` before producing results.

## Layout

| Path | Content |
|---|---|
| `python/signed_roles/` | Network format, sources, builders, correlation null, Julia runner |
| `julia/SignedRoles/` | Julia package: loading, null, spectral and cleavage statistics, ops registry |
| `julia/*.jl` | Command-line entry points: `<out.csv> <network.edges.arrow>...` |
| `scripts/` | Fetch, build, analyze, `run_experiment.py` |
| `configs/` | Source and network configs; `experiments/` for runs |
| `docs/` | One note per analysis, with results and weaknesses |
| `tests/` | Python tests; `tests/parity/` holds thesis reference outputs |

## Setup

Runs in WSL2 (Ubuntu) or Linux. On Windows, Smart App Control blocks the
unsigned DLLs Julia compiles, so the repo lives inside WSL
(`~/projects/signed-networks-cleavages`).

```bash
curl -fsSL https://install.julialang.org | sh
sudo apt install -y python3-venv
python3 -m venv .venv
.venv/bin/pip install -e ".[dev,climate]"
julia --project=julia/SignedRoles -e "using Pkg; Pkg.instantiate()"
```

```bash
.venv/bin/ruff check python scripts tests
.venv/bin/python -m pytest
julia --project=julia/SignedRoles -e "using Pkg; Pkg.test()"
```

CI (`.github/workflows/ci.yml`) runs the same three checks on every push to
`main` and every pull request.

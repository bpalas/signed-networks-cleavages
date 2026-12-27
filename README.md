# signed-networks-cleavages

> **[When Polarization Changes, Do the Divides Change Too?](docs/spec.md#1-pregunta-principal)**
>
> A polarization index says how strongly two sides oppose each other. It does not say whether they are still the same sides, or how many issues they organize.

The working question follows three dimensions separately: the intensity of a
division, who is on each side, and how many issues the same division organizes.
The first results are exploratory. The protocol to confirm them is written but
has not been run. See the [question, claims and calendar](docs/spec.md), the
[definition of a cleavage with a four-actor example](docs/research/cleavage.md),
the [mathematical derivations](docs/research/cleavage-memory.md) and the
[strict test of global versus local information](docs/research/predictive-memory.md).

## Research guide

Start with the [current priorities and next test](docs/research/status.md).
See the [research questions and evidence criteria](docs/research/questions.md)
for the study design.
The two central questions concern shared divisions across topics and their
evolution over time. The map tracks method validation and exploratory findings
separately, with a proposed independent test for each finding.

| Workstream | Entry point |
|---|---|
| Research question, comparisons and sources | [Roadmap](docs/roadmap.md) · [Focused literature review](docs/research/prior-art.md) |
| Cross-domain comparison | [Voting and film preferences](docs/research/cross-domain.md) · [Results by window](docs/research/domain-summary.csv) |
| Chile v5 | [Two held-out topics](docs/research/chile-v5.md) · [Open topic pilot and blinded review](docs/research/topic-pilot.md) |
| Open topic discovery, CPU and GPU | [Installation and runs](docs/research/edge-topics.md) · [Chile and custom Parquet input](scripts/cluster_edges.py) |
| Data and overlap between topics | [Arrow schema](shared/schema.md) · [Coverage script](scripts/topic_overlap.py) |
| Controlled experiments | [Paired simulations](scripts/simulate_multiplex.py) · [Expected outcomes](docs/roadmap.md#primer-control-reproducible) |
| Temporal estimation | [Time and topic controls](docs/research/supra-controls.md) · [Supra-Laplacian prototype](docs/supra.md) · [Experiment](configs/experiments/supra.yaml) |

Keep hypotheses and decision criteria in `docs/research/`, reusable estimators
in `julia/SignedRoles/src/`, and data builders in `python/signed_roles/builders/`.
Use `scripts/` for entry points and `configs/experiments/` for repeatable runs.
Link each result from the roadmap to its configuration or reproduction command.

The thesis defines a cleavage
(DF4) as a bipartition of a signed network that is antagonistic (Cl1),
aligned across topics (Cl2), persistent over time (Cl3) and anchored in
external groups (Cl4), each clause against its own null. The repo builds
signed networks from many fields and tests the same four clauses on each,
with politics as the calibration case (`docs/df4.md`).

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
| `df4` | Thesis definition of cleavage (Cl1 to Cl4) on politics, controls and other fields |
| `cleavage-search` | Screening of Cl1 (axis, camps, symmetry, extent) against the SCM-FT null, with ranking |
| `new-domains` | Games, yeast genetics, brain and climate networks with their factor nulls |

## Method

| Piece | Where | Doc |
|---|---|---|
| **Cleavage, thesis DF4: antagonistic, aligned, persistent, anchored** | `julia/SignedRoles/src/df4.jl`, `julia/df4.jl`, `scripts/df4.py` | `docs/df4.md` |
| SCM-FT signed null and its power (free edges) | `julia/SignedRoles/src/null.jl`, `scan.jl` | `docs/null-power.md` |
| Axis count against the null | `julia/axis_count.jl` | `docs/power-and-axes.md` |
| Cl1 screening: axis, camps, symmetry, extent | `julia/SignedRoles/src/cleavage.jl`, `scripts/cleavage_search.py` | `docs/cleavage-search.md` |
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

# signed-networks-cleavages

> **[¿Cuándo una división política constituye un clivaje?](docs/research/cleavage.md)**
>
> ¿Bajo qué condiciones los conflictos de distintas capas de una red se organizan alrededor de un mismo eje de división, y cómo emerge, persiste o desaparece ese eje en el tiempo?

## [The Geometry and Memory of Social Cleavages](docs/spec.md)

**[Current priorities and evidence](docs/paper/priorities.md).** The next
test asks whether a common partition still separates opposing camps when
the actors partly change. The [identification study](docs/studies/identification/README.md)
finds high power for a strong judicial division against nearly orthogonal
rotations. In the [free-rotation audit](docs/paper/calibration.md), accidental
overlap can also yield transfer. The [multilayer definition](docs/paper/definition.md)
is still a proposal.

Can the same division organize several issues, persist through time and
predict agreement on **two future issues excluded from training**?
The [first pilot](docs/studies/scotus/README.md) covers 288 divided Supreme
Court cases. Both targets beat a fixed-margin null in 30 of 30 overlapping
exclusions and improve on a historical rate rule in 21. Only one or two
distinct partitions occur per period. The proposed reliability ranking
based on concentration and memory did not hold.

The [UN study](docs/studies/un/README.md) evaluates 60 overlapping exclusions
on previously explored votes. Only eight allow a varying conditional statistic
on both issues. Economic development and human rights pass Holm in two
periods. Only the later period also beats the rate rule on both issues.
The historical mean forecasts the gain better than the geometry models
at all three temporal cuts.

[Claims and next experiment](docs/paper/claims.md) ·
[Reproduction and project structure](docs/paper/repository.md) ·
[Integration history](docs/paper/integration.md) ·
[Companion study on text and data](docs/paper/text-and-data.md)

The proposed paper separates the existence of an antagonistic, cross-issue,
persistent division from its incremental forecasting value. See the
[four-actor example](docs/research/cleavage.md),
[mathematical derivations](docs/research/cleavage-memory.md) and
[strict test of global versus local information](docs/research/predictive-memory.md).

## Experimentos

**[01 · Capacidad predictiva temporal](docs/research/c2-pilot.md)**

¿Puede una división política aprendida en el pasado anticipar acuerdos y
conflictos entre actores sin historial conjunto en la red observada?
El informe muestra cuántos pronósticos se cumplen para cada signo y a
qué proporción de las parejas nuevas alcanza el modelo.

[Resultados de los experimentos 01–05](docs/research/experiments/README.md) · [Experimentos pendientes e issues](docs/research/experiments/README.md#experimentos-pendientes)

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

The [study guide](docs/paper/repository.md) maps new protocols to estimators,
tests, tables and figures. Historical evidence stays in `docs/research/`.

The thesis defines a cleavage
(DF4) as a bipartition of a signed network that is antagonistic (Cl1),
aligned across topics (Cl2), persistent over time (Cl3) and anchored in
external groups (Cl4), each clause against its own null. The repo builds
signed networks from many fields and tests the same four clauses on each,
with politics as the calibration case (`docs/df4.md`).

The working target is PLOS Complex Systems / COMPLEX NETWORKS 2026.
The [paper plan](docs/spec.md) distinguishes the internal target date from
the official call. This project grew out of the MSc thesis
`tesis-msc-datascience` (Chilean elite case).

## Pipeline

```
sources ──fetch──> data/raw ──builders──> data/processed/<domain>/<id>.edges.arrow
                                                   │
                         Julia (SignedRoles): statistics on A and on SCM-FT null samples
                                                   │
                         Python: clauses, levels, ranking ──> results/<experiment>/
```

The historical DF4 pipeline exchanges Arrow files between Python and Julia
under the [shared schema](shared/schema.md). The new pilot splits original
decisions before projection and runs in Python. After [setup](#setup), run

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml
```

The runner writes the outputs and a `run.json` (commit, dirty flag, config, commands,
timings) to the experiment's `output` folder. `--dry-run` prints the commands.

| Experiment | What it does |
|---|---|
| [`cleavage-pilot`](configs/experiments/cleavage-pilot.yaml) | Two unseen issues in a future period, conditional tests and [figure](docs/studies/scotus/transfer.svg) |
| [`un-cleavage`](configs/experiments/un-cleavage.yaml) | First appearances, fixed-margin support, sensitivity and [temporal forecasts](docs/studies/un/reliability.svg) |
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
.venv/bin/pip install -e ".[dev,climate,derstandard]"
julia --project=julia/SignedRoles -e "using Pkg; Pkg.instantiate()"
```

```bash
.venv/bin/ruff check python scripts tests
.venv/bin/python -m pytest
julia --project=julia/SignedRoles -e "using Pkg; Pkg.test()"
```

CI (`.github/workflows/ci.yml`) runs the same three checks on every push to
`main` and every pull request.

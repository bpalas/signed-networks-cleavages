# signed-networks-cleavages

**[Español](README.md)** · English · [Paper outline](docs/spec.md) · [Contributor guide](CLAUDE.md)

## The Geometry and Memory of Social Cleavages in Signed Networks

**When do conflicts across issues and over time pit the same groups against each other?**

Two networks can exhibit equally intense conflict even as people switch sides. We study which divisions persist, which issues they span and how long they last. Each layer of a signed network represents one issue in one period. An edge can take its sign from a direct interaction or from the difference between observed agreement and the agreement expected under a null model.

[Four-actor example](docs/research/cleavage.md) · [Strict definition and proof](docs/paper/mathematical-properties.md) · [Evidence and limits](docs/paper/claims.md)

### Three contributions

| Question | What we measure | Current evidence |
|---|---|---|
| **1. Definition.** Who belongs to each camp? | Cohesion within each camp, opposition between camps and the margin by which the same partition outperforms every alternative assignment. | [Study 15A](docs/studies/cleavage/README.md) verifies the calculation on synthetic examples. Calibration with real observations is still pending. |
| **2. Geometry and identification.** How many divisions are there, and when can we distinguish them? | Strength, similarity, effective dimension, coverage and statistical power. | [Studies 13](docs/studies/identification/README.md) and [14](docs/studies/definition/README.md) show that the available support varies across datasets. Similarity can remain high as membership changes. |
| **3. Memory.** What persists, and what can it predict? | Continuity of membership and forecasts of agreement on two issues excluded from training and evaluated in a future period. | Some pilots show transfer. We have yet to establish a general forecasting advantage for memory over the historical mean. |

Identifying a structural cleavage, linking it to independently observed social groups and assessing its predictive value require separate tests. The [research plan](docs/paper/priorities.md) prioritizes identifying which division persists. The next step is to measure how often the method errs and when it should withhold a verdict under noise or partial turnover.

### Reproduce Study 15A

Run these commands from the repository root on Linux or WSL with Python 3.11 or later. If the package and test dependencies are already installed in the virtual environment, run only the last two lines. This study uses only Python and synthetic data.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-validation.yaml
.venv/bin/python -m pytest tests/test_cleavage.py tests/test_cleavage_validation.py
```

The program estimates the camps on a separate set of decisions, evaluates them across two issues and two periods, and enumerates all 1,860 tables under the null model for **a single layer**. See the [results](docs/studies/cleavage/synthetic-results.csv), [exact distribution](docs/studies/cleavage/single-layer-null.csv) and [protocol](docs/studies/cleavage/protocol.md). Exact enumeration of partitions supports complete panels of 4 to 16 actors. The mathematical guarantee describes how well a fixed partition withstands perturbations to the matrix. Statistical error remains to be quantified.

### Data and scope

| Source | Role in the paper |
|---|---|
| [US Supreme Court](docs/studies/scotus/README.md) | First development case for the exact definition. A common panel of nine justices makes it feasible to compare all assignments. |
| [DerStandard](docs/research/derstandard-align.md) | Upvotes and downvotes on comments express support and rejection. Analysis must account for direction, activity and unobserved pairs. |
| [US Senate](docs/research/senate-topics.md) | Persistence and links to party affiliation. Use the 2,513 bills from 1945–1988 for development. Keep 1989–2016 in reserve for cross-issue transfer. |
| [United Nations](docs/studies/un/README.md) and [European Parliament](docs/paper/identification.md) | Limits of identification and variation in voting margins. [Birdwatch](docs/research/birdwatch-axes.md) provides a separate test of dimensionality. |
| [Chile v5](docs/paper/text-and-data.md) | Companion paper on inferring topics from text, human validation and data suitable for redistribution. |

**Pilot results.** Across 288 divided Supreme Court cases, predictions on both held-out issues beat the fixed-margin null in all 30 overlapping holdouts. They beat the individual-rate baseline on both issues in 21. At the UN, only 8 of 60 holdouts allowed the test statistic to vary on both issues. Economic development and human rights passed Holm correction in two periods. Only in the later period did predictions also beat the rate baseline on both issues. The historical mean forecast the gain with lower error at all three time cuts. These pilots preceded Study 15A.

## Experiments

The [research status](docs/research/status.md), [questions](docs/research/questions.md), [roadmap](docs/roadmap.md) and [prior work](docs/research/prior-art.md) distinguish exploratory evidence from confirmation. The working target for the main paper is PLOS Complex Systems / COMPLEX NETWORKS 2026, subject to [verification of the call](docs/spec.md).

| Research area | Starting points |
|---|---|
| Memory and prediction | [Derivations](docs/research/cleavage-memory.md) · [New pairs](docs/research/c2-pilot.md) · [Global and local information](docs/research/predictive-memory.md) · [Experiments 01–05](docs/research/experiments/README.md) |
| Comparisons | [Voting and film preferences](docs/research/cross-domain.md) · [Time windows](docs/research/domain-summary.csv) · [Simulations](scripts/simulate_multiplex.py) |
| Chile and topic classification | [Pilot](docs/research/chile-v5.md) · [Blinded review](docs/research/topic-pilot.md) · [CPU and GPU](docs/research/edge-topics.md) · [Parquet input](scripts/cluster_edges.py) |
| Layers and time | [Topic coverage](scripts/topic_overlap.py) · [Controls](docs/research/supra-controls.md) · [Supra-Laplacian](docs/supra.md) · [Configuration](configs/experiments/supra.yaml) |

## Reproducing the studies

This work builds on the MSc thesis `tesis-msc-datascience` on Chilean elites. The [original DF4 framework](docs/df4.md) tests antagonism, cross-issue alignment, persistence and anchoring in external groups, each against its own null model. Python and Julia exchange networks in [Arrow format](shared/schema.md). The voting pilots split the original decisions before projecting the network.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml
.venv/bin/python scripts/run_experiment.py configs/experiments/un-cleavage.yaml
```

The empirical pilots require local copies of the source data or a download. The [runner](scripts/run_experiment.py) writes outputs to `results/` along with a `run.json` file recording the version, configuration, commands and timings. Use `--dry-run` to preview the commands. See the figures for the [Supreme Court](docs/studies/scotus/transfer.svg) and the [UN](docs/studies/un/reliability.svg).

The original configurations remain available for [building networks](configs/experiments/build-data.yaml), [reproducing DF4](configs/experiments/df4.yaml), [screening for divisions](configs/experiments/cleavage-search.yaml) and [studying other domains](configs/experiments/new-domains.yaml).

<a id="layout"></a>

## Repository layout

| Path | Contents |
|---|---|
| [python/signed_roles/](python/signed_roles/) | Data sources, network builders, estimators and Julia runner |
| [julia/SignedRoles/](julia/SignedRoles/) | Data loading, null models, spectral statistics and node roles. Command-line entry points in [julia/](julia/) |
| [scripts/](scripts/) and [configs/experiments/](configs/experiments/) | Data preparation, experiments, configurations and figures |
| [docs/](docs/) and [tests/](tests/) | Protocols, evidence, limitations, tests and [parity with the thesis](tests/parity/) |

The [reproduction guide](docs/paper/repository.md) explains how to go from a research question to a figure. For earlier implementations, see [null models](docs/null-power.md), [axes](docs/power-and-axes.md), [cleavage search](docs/cleavage-search.md), [profiles](docs/cleavage-profile.md), [triangles](docs/predict-cleavage.md), [correlations](docs/correlation-null.md), [roles](docs/validation-roles.md) and [integration history](docs/paper/integration.md).

<a id="setup"></a>

## Full setup and tests

On Linux or WSL with Python 3.11+ and Julia 1.x installed, create the virtual environment as shown above and install the extras used in [continuous integration](.github/workflows/ci.yml).

```bash
.venv/bin/python -m pip install -e ".[dev,climate,derstandard]"
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.instantiate()'
.venv/bin/ruff check python scripts tests
.venv/bin/python -m pytest
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.test()'
```

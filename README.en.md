# signed-networks-cleavages

**[Español](README.md)** · English · [Paper outline](docs/spec.md) · [Contributor guide](CLAUDE.md)

## The Geometry and Memory of Social Cleavages in Signed Networks

**When do conflicts across issues and over time pit the same groups against each other?**

Two networks can exhibit equally intense conflict even as people switch sides. We study which divisions persist, which issues they span and how long they last. Each layer of a signed network represents one issue in one period. An edge can take its sign from a direct interaction or from the difference between observed agreement and the agreement expected under a null model.

[Four-actor example](docs/research/cleavage.md) · [Strict definition and proof](docs/paper/mathematical-properties.md) · [Evidence and limits](docs/paper/claims.md)

### Three contributions

| Question | What we measure | Current evidence |
|---|---|---|
| **1. Definition.** Who belongs to each camp? | Cohesion within each camp, opposition between camps and the margin by which the same partition outperforms every alternative assignment. | [Study 15A](docs/studies/cleavage/README.md) verifies the calculation on synthetic examples. The court analysis is exploratory. |
| **2. Geometry and identification.** How many divisions are there, and when can we distinguish them? | Strength, similarity, effective dimension, coverage and statistical power. | [Studies 13](docs/studies/identification/README.md) and [14](docs/studies/definition/README.md) show that the available support varies across datasets. Similarity can remain high as membership changes. |
| **3. Memory.** What persists, and what can it predict? | Continuity of membership and forecasts of agreement on two issues excluded from training and evaluated in a future period. | Some pilots show transfer. We have yet to establish a general forecasting advantage for memory over the historical mean. |

Identifying a structural cleavage, linking it to independently observed social groups and assessing its predictive value require separate tests. The [research plan](docs/paper/priorities.md) prioritizes identifying which division persists. The next step is to distinguish changing membership from estimation noise.

### Development results · 15B, 15C and 16

Across [8,400 simulations and 242 court cases](docs/studies/turnover/README.md), we tested sensitivity to signal and sampling. The same partition wins in all four Court layers but in only 36.5% of bootstrap samples. Allowing one disagreement per layer raises this to 70.6%. Conditioning on both judge and case totals leaves the training partition unidentified. Senate alignment survives membership differences, and forum forecasts retain predictive value despite disagreements. These studies establish no universal turnover threshold.

[Data and versions](docs/paper/datasets.md) · [Protocol](docs/studies/turnover/protocol.md) · [Forum results](docs/studies/turnover/forum.md) · [Senate](docs/studies/turnover/senate16.csv)

With the environment installed, run the studies in order. The runner downloads Court and Senate sources if missing from cache. The forum analysis uses published aggregates.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/turnover.yaml
```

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

The [data catalogue](docs/paper/datasets.md) lists versions, units of observation, scripts, link checks and access restrictions in Spanish. The first column links to the sources and the second to our analyses.

| Source | Use and scope |
|---|---|
| [US Supreme Court · SCDB 2015_03](https://github.com/mjbommar/scotus-predict-v2/tree/e34e372efb6e20a3d35799ac4013540ee00d5380/data/input) | [Pilot with nine justices](docs/studies/scotus/README.md) and [strict identity test](docs/studies/turnover/protocol.md). We record majority or dissent status in each case. |
| [DerStandard · Dataverse BSC](https://doi.org/10.82201/RVQGUG) | [Ratings directed at authors](docs/research/derstandard-align.md) and [agreement between voters](docs/research/derstandard-persistence.md). Individual votes lack timestamps. |
| [US Senate · Voteview](https://voteview.com/data) · [Vote archive](https://github.com/schochastics/congress/tree/f6aa8844a396cb33f4d8f757789d3fb8ae1a17d1/data/processed/votes) · [Policy Agendas](https://www.comparativeagendas.net/us) | [2,513 bills in 1945–1988](docs/research/senate-topics.md) for development. Study 16 uses 1985–1988 votes without Policy Agendas labels. Cross-issue transfer in 1989–2016 remains in reserve. |
| [United Nations · Voeten via TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23) | [Votes by resolution, 1990–2019](docs/studies/un/README.md). We measure when fixed margins prevent identification. |
| [European Parliament · HowTheyVote](https://github.com/HowTheyVote/data/releases/tag/2026-12-19) | [Identification simulations](docs/studies/identification/README.md) with actual participation and margins from 2019–2024 procedures. |
| [Birdwatch · 2021 archive](https://github.com/katyasmpsn/thesis/tree/2c7e8d2468552cf5f8ab1906c6f369d8e5323566/data) | [Dimensionality check](docs/research/birdwatch-axes.md) based on note ratings. |
| [MovieLens 1M · GroupLens](https://grouplens.org/datasets/movielens/1m/) | [Earlier cross-genre comparison](docs/research/cross-domain.md) based on movie ratings. |
| [Chile v5 · private access](https://huggingface.co/datasets/bpalacios/red-v5-chile) | [Companion paper](docs/paper/text-and-data.md) on topics inferred from news, human validation and publication rights. |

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

# signed-networks-cleavages

**Español** · [English version](README.en.md) · [Plan del artículo](docs/spec.md) · [Guía de trabajo](CLAUDE.md)

## The Geometry and Memory of Social Cleavages in Signed Networks

**¿Cuándo los conflictos de distintos temas y períodos enfrentan a los mismos bandos?**

Dos redes pueden tener la misma intensidad de conflicto aunque cambien las personas que se enfrentan. Estudiamos qué división permanece, en qué temas aparece y cuánto dura. Cada capa de la red signada representa un tema en un período. El signo puede proceder de una interacción directa o de la diferencia entre el acuerdo observado y el esperado bajo un modelo nulo.

[Ejemplo con cuatro actores](docs/research/cleavage.md) · [Definición estricta y demostración](docs/paper/mathematical-properties.md) · [Evidencia y límites](docs/paper/claims.md)

### Tres contribuciones

| Pregunta | Qué medimos | Estado |
|---|---|---|
| **1. Definición.** ¿Quiénes forman los bandos? | Cohesión dentro de cada bando, oposición entre ambos y ventaja de la misma partición frente a cualquier reasignación. | El [estudio 15A](docs/studies/cleavage/README.md) verifica el cálculo en ejemplos sintéticos. La evaluación judicial es exploratoria. |
| **2. Geometría e identificación.** ¿Cuántas divisiones hay y cuándo se distinguen? | Fuerza, semejanza, dimensión efectiva, cobertura y potencia. | Los [estudios 13](docs/studies/identification/README.md) y [14](docs/studies/definition/README.md) muestran que el soporte varía entre fuentes. Una semejanza alta admite recambio. |
| **3. Memoria.** ¿Qué persiste y qué permite anticipar? | Continuidad de integrantes y pronóstico de coincidencias en dos temas futuros excluidos del ajuste. | Hay transferencia en algunos pilotos. Falta demostrar una ventaja general de la memoria sobre la media histórica. |

La identificación de un clivaje estructural, su anclaje en grupos sociales observados y su valor predictivo requieren pruebas distintas. El [plan de trabajo](docs/paper/priorities.md) da prioridad a la identidad de la división. El siguiente paso es separar el recambio observado del ruido de estimación.

### Resultados de desarrollo · 15B, 15C y 16

En [8.400 simulaciones y 242 casos judiciales](docs/studies/turnover/README.md) comprobamos cuánto depende la identidad exacta de la señal y la muestra. En la Corte la partición se repite en las cuatro capas, pero solo en el 36,5 % de las remuestras. Admitir una discrepancia por capa eleva la cifra al 70,6 %. Con tasas por juez y caso, el ajuste queda indeterminado. El Senado muestra alineación pese a cambios de integrantes y el foro conserva acierto predictivo con discrepancias. No hay un porcentaje universal de recambio.

[Datos y versiones](docs/paper/datasets.md) · [Protocolo](docs/studies/turnover/protocol.md) · [Resultados del foro](docs/studies/turnover/forum.md) · [Senado](docs/studies/turnover/senate16.csv)

Con el entorno instalado, ejecutar los estudios en orden. Se descargan las fuentes de la Corte y el Senado si faltan en la caché. El foro usa agregados publicados.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/turnover.yaml
```

### Reproducir el estudio 15A

Desde la raíz con Python 3.11 o posterior, en Linux o WSL. Si el entorno ya incluye el paquete y las dependencias de prueba, basta con ejecutar las dos últimas líneas. Este estudio usa solo Python y datos sintéticos.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-validation.yaml
.venv/bin/python -m pytest tests/test_cleavage.py tests/test_cleavage_validation.py
```

El programa ajusta los bandos con decisiones separadas, los comprueba en dos temas por dos períodos y enumera las 1.860 tablas del nulo de **una capa**. Ver [resultados](docs/studies/cleavage/synthetic-results.csv), [distribución exacta](docs/studies/cleavage/single-layer-null.csv) y [protocolo](docs/studies/cleavage/protocol.md). La enumeración de particiones admite paneles completos de 4 a 16 actores. La garantía matemática para una partición fija describe su resistencia a perturbaciones de la matriz. Sigue pendiente cuantificar el error estadístico.

### Fuentes y alcance

El [catálogo de datos](docs/paper/datasets.md) reúne versiones, unidades de observación, scripts, estado de los enlaces y restricciones de acceso. La primera columna lleva a las fuentes y la segunda a lo que medimos con ellas.

| Fuente | Uso y alcance |
|---|---|
| [Corte Suprema de EE. UU. · SCDB 2015_03](https://github.com/mjbommar/scotus-predict-v2/tree/e34e372efb6e20a3d35799ac4013540ee00d5380/data/input) | [Piloto con nueve jueces](docs/studies/scotus/README.md) y [prueba de identidad estricta](docs/studies/turnover/protocol.md). Registramos mayoría o disidencia por caso. |
| [DerStandard · Dataverse BSC](https://doi.org/10.82201/RVQGUG) | [Valoraciones dirigidas al autor](docs/research/derstandard-align.md) y [coincidencia entre votantes](docs/research/derstandard-persistence.md). Los votos carecen de fecha individual. |
| [Senado de EE. UU. · Voteview](https://voteview.com/data) · [Copia de los votos](https://github.com/schochastics/congress/tree/f6aa8844a396cb33f4d8f757789d3fb8ae1a17d1/data/processed/votes) · [Policy Agendas](https://www.comparativeagendas.net/us) | [2.513 proyectos en 1945–1988](docs/research/senate-topics.md) para desarrollo. El estudio 16 usa votos de 1985–1988 sin etiquetas de Policy Agendas. La transferencia entre temas de 1989–2016 sigue reservada. |
| [ONU · Voeten vía TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23) | [Votos por resolución, 1990–2019](docs/studies/un/README.md). Medimos cuándo los márgenes impiden identificar una división. |
| [Parlamento Europeo · HowTheyVote](https://github.com/HowTheyVote/data/releases/tag/2026-12-19) | [Simulaciones de identificación](docs/studies/identification/README.md) con participación y márgenes de procedimientos de 2019–2024. |
| [Birdwatch · archivo de 2021](https://github.com/katyasmpsn/thesis/tree/2c7e8d2468552cf5f8ab1906c6f369d8e5323566/data) | [Contraste de dimensionalidad](docs/research/birdwatch-axes.md) mediante votos sobre notas. |
| [MovieLens 1M · GroupLens](https://grouplens.org/datasets/movielens/1m/) | [Comparación previa entre géneros](docs/research/cross-domain.md) a partir de valoraciones de películas. |
| [Chile v5 · acceso privado](https://huggingface.co/datasets/bpalacios/red-v5-chile) | [Segundo artículo](docs/paper/text-and-data.md) sobre temas inferidos de prensa, validación humana y derechos de publicación. |

**Resultados de los pilotos.** En 288 casos divididos de la Corte, ambos temas superaron el nulo de márgenes fijos en 30 de 30 exclusiones solapadas. Ambos mejoraron sobre las tasas individuales en 21. En la ONU, solo 8 de 60 exclusiones permitían variar el estadístico en ambos temas. Economía y derechos humanos pasaron la corrección de Holm en dos períodos. Solo en el último mejoraron también frente a las tasas en ambos destinos. La media histórica pronosticó la ventaja con menor error en los tres cortes. Los pilotos se realizaron antes del estudio 15A.

## Experimentos

El [estado científico](docs/research/status.md), las [preguntas](docs/research/questions.md), la [hoja de ruta](docs/roadmap.md) y los [antecedentes](docs/research/prior-art.md) distinguen evidencia exploratoria y confirmación. Apuntamos a PLOS Complex Systems / COMPLEX NETWORKS 2026, sujeto a [verificación de la convocatoria](docs/spec.md).

| Línea | Dónde empezar |
|---|---|
| Memoria y predicción | [Derivaciones](docs/research/cleavage-memory.md) · [Parejas nuevas](docs/research/c2-pilot.md) · [Información global y local](docs/research/predictive-memory.md) · [Experimentos 01–05](docs/research/experiments/README.md) |
| Comparaciones | [Votos y preferencias cinematográficas](docs/research/cross-domain.md) · [Ventanas](docs/research/domain-summary.csv) · [Simulaciones](scripts/simulate_multiplex.py) |
| Chile y clasificación de temas | [Piloto](docs/research/chile-v5.md) · [Lectura ciega](docs/research/topic-pilot.md) · [CPU y GPU](docs/research/edge-topics.md) · [Entrada Parquet](scripts/cluster_edges.py) |
| Capas y tiempo | [Cobertura temática](scripts/topic_overlap.py) · [Controles](docs/research/supra-controls.md) · [Supra-Laplaciano](docs/supra.md) · [Configuración](configs/experiments/supra.yaml) |

## Reproducción de los estudios

El trabajo parte de la tesis de máster `tesis-msc-datascience` sobre las élites chilenas. El [DF4 histórico](docs/df4.md) contrasta antagonismo, alineación temática, persistencia y anclaje, cada uno con su propio nulo. Intercambia redes en [Arrow](shared/schema.md) entre Python y Julia. Los pilotos de votaciones separan las decisiones originales antes de proyectar la red.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml
.venv/bin/python scripts/run_experiment.py configs/experiments/un-cleavage.yaml
```

Los pilotos empíricos requieren las fuentes locales o su descarga. El [ejecutor](scripts/run_experiment.py) escribe en `results/` las salidas y un `run.json` con versión, configuración, comandos y tiempos. `--dry-run` muestra los comandos. Ver las figuras de [la Corte](docs/studies/scotus/transfer.svg) y [la ONU](docs/studies/un/reliability.svg).

También se conservan las configuraciones para [construir las redes](configs/experiments/build-data.yaml), [reproducir DF4](configs/experiments/df4.yaml), [buscar divisiones](configs/experiments/cleavage-search.yaml) y [estudiar otros dominios](configs/experiments/new-domains.yaml).

<a id="layout"></a>

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| [python/signed_roles/](python/signed_roles/) | Fuentes, constructores de redes, estimadores y ejecución de Julia |
| [julia/SignedRoles/](julia/SignedRoles/) | Carga, modelos nulos, estadísticos espectrales y roles. Entradas de consola en [julia/](julia/) |
| [scripts/](scripts/) y [configs/experiments/](configs/experiments/) | Preparación, experimentos, configuraciones y figuras |
| [docs/](docs/) y [tests/](tests/) | Protocolos, evidencia, límites, pruebas y [paridad con la tesis](tests/parity/) |

La [guía de reproducción](docs/paper/repository.md) explica cómo pasar de una pregunta a una figura. Para las implementaciones previas consultar [modelos nulos](docs/null-power.md), [ejes](docs/power-and-axes.md), [búsqueda de divisiones](docs/cleavage-search.md), [perfiles](docs/cleavage-profile.md), [triángulos](docs/predict-cleavage.md), [correlaciones](docs/correlation-null.md), [roles](docs/validation-roles.md) e [historial de integración](docs/paper/integration.md).

<a id="setup"></a>

## Instalación completa y pruebas

En Linux o WSL, con Python 3.11+ y Julia 1.x instalados, crear el entorno como se indica arriba e instalar los extras de la [integración continua](.github/workflows/ci.yml).

```bash
.venv/bin/python -m pip install -e ".[dev,climate,derstandard]"
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.instantiate()'
.venv/bin/ruff check python scripts tests
.venv/bin/python -m pytest
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.test()'
```

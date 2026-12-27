# Spec · Organización del proyecto y del paper

> Borrador 2026-12-20. Título tentativo (propuesta de Martín):
> **Tracking the Structure and Evolution of Political Cleavages in Signed Networks.**
> Envío: PLOS Complex Systems, número especial COMPLEX NETWORKS 2026, 19-mar-2027.

Este documento fija qué pregunta responde el paper, qué evidencia la sostiene
y cómo se ordena el repositorio para producir esa evidencia. Lo que no aporta
a la pregunta se archiva para el paper de generalización. Las decisiones
abiertas están al final y requieren acuerdo del equipo antes de mover archivos.

## 1. Pregunta principal

**Reformulación propuesta tras los pilotos.** [¿Cuándo una división política
constituye un clivaje?](research/cleavage.md) Un mismo nivel de polarización
por capa admite conflictos cruzados, bandos persistentes o realineamiento.
El propósito es identificarlos con una misma trayectoria de particiones.
El título de trabajo propuesto es *From Polarization to Cleavage: Identifying
Persistent Divisions Across Issues in Signed Networks*. Se conserva el título
original arriba para discusión del equipo.

[The Predictive Memory of Social Conflict](research/predictive-memory.md)
queda como prueba de alcance. Su hipótesis exigente requiere utilidad
incremental en parejas sin historial ni vecinos comunes con afiliaciones
fechadas. No es requisito de existencia del clivaje. La reformulación es
posterior a la evidencia disponible y no modifica el veredicto de esas pruebas.

### Pregunta empírica

**¿Cuándo los conflictos sobre distintos temas dividen a los mismos actores
en los mismos dos bandos, qué temas sostienen esa división y cómo cambia en
el tiempo?**

En inglés, para el paper:

> *When do conflicts over different issues split the same actors into the same
> two camps, which issues carry that split, and how does it change over time?*

El título original organiza las siguientes dimensiones.

| Título | Pregunta | Qué se mide | Pregunta del roadmap |
|---|---|---|---|
| *Structure* | ¿Existe un eje común y qué temas lo sostienen? | Antagonismo contra el nulo, transferencia entre temas reservados y papel de cada tema | C1 |
| *Evolution* | ¿Emerge, persiste, se reorganiza o se disuelve? | Transferencia del pasado al presente y continuidad de bandos en un panel común | C2 |
| *Tracking* | ¿Cuándo podemos afirmarlo con los datos disponibles? | Potencia y casos indeterminados | M1–M4 |

### Subpreguntas

- **RQ0 · Existencia.** En cada período, ¿hay una bipartición antagónica
  más allá de lo que explican grados y proporción de signos? (Cl1 contra
  SCM-FT). Un período sin clivaje sale del resto del análisis y se informa.
- **RQ1 · Estructura por temas.** Con un tema reservado, ¿el eje de los
  demás anticipa sus signos? Construir la matriz T[i, j]: ventaja sobre el
  nulo del eje aprendido solo con el tema *i* al predecir el tema *j*, con
  igual presupuesto de pares. De ella salen tres papeles:
  - **Organizador**: su eje predice a muchos otros temas (fila alta).
  - **Alineado**: lo predice el eje común (columna alta).
  - **Transversal**: tiene antagonismo propio pero no transfiere en ninguna dirección.
- **RQ2 · Más allá de la coalición.** ¿El eje común es solo
  gobierno contra oposición? Comparar con la partición por coalición (Cl4)
  y repetir RQ1 dentro de cada coalición. La transferencia dentro de un bloque
  sugiere estructura adicional. Para llamarla clivaje hay que establecer
  también antagonismo y persistencia.
- **RQ3 · Evolución.** ¿Cambian los bandos, cambian los temas que los
  dividen o cambian ambos? Separar continuidad de posiciones en el panel
  común y cambio en la matriz T entre períodos (emergencia, persistencia,
  realineamiento, disolución; ver [questions.md](research/questions.md)).

### Afirmaciones candidatas del paper

Cada afirmación tiene una figura, una configuración reproducible y una nota.
El estado se lleva en `docs/paper/claims.md` (sección 4).

| ID | Afirmación | Caso principal | Réplica o control | Estado actual |
|---|---|---|---|---|
| K1 | Un test de transferencia con tema reservado y nulo estratificado distingue eje común, conflictos cruzados e información insuficiente | Simulación pareada | ONU, Corte Suprema, MovieLens como control negativo | Exploratoria, con resultados en las tres fuentes |
| K2 | En Chile hay un eje común entre temas, y los temas no lo sostienen por igual | Chile v5, 2014–2025 | ONU por asunto | Señal en previsión y seguridad. Faltan capas validadas y matriz completa |
| K3 | El papel de un tema cambia con el tiempo, aunque los bandos persistan | Chile alrededor de 2019 | ONU por quinquenio | Pendiente |
| K4 | La organización por temas no se reduce a la coalición | Chile con coalición como Cl4 | Corte Suprema con nominador | Pendiente |

## 2. Alcance

**Dentro del paper.** Redes temporales con signo y varias capas temáticas
entre actores políticos. Chile v5 es el caso principal. La ONU y la Corte
Suprema replican con votos observados. Birdwatch y MovieLens sirven como
contraste fuera de la política y como caso donde el método debe decir que no
hay eje compartido.

**Fuera del paper, archivado para la generalización.** Finanzas, regulación
génica, cerebro, clima, juegos, prevalencia en Netzschleuder y roles de nodos.
Ese trabajo se conserva y se reutiliza cuando el método se exprese para
capas y nodos arbitrarios. [priorities.md](priorities.md) queda reemplazado
por esta sección.

**Regla para el futuro.** El método se escribe en vocabulario general (nodos,
capas, períodos) y la política entra como instancia. Así la generalización
cambia los datos y la interpretación, no el código.

## 3. Unidad de análisis y contrato de datos

Todos los casos se reducen a la misma tabla: una observación con signo entre
dos actores, en una capa y un período, ligada a la unidad que se reserva
completa en validación (artículo, resolución, caso judicial, nota).

Extender `topics.arrow` de [shared/schema.md](../shared/schema.md) con

| Columna | Tipo | Regla |
|---|---|---|
| `unit` | String | artículo, resolución o caso; toda la unidad cae en la misma partición |
| `layer_version` | String | identificador de la versión congelada de capas |

Las capas de Chile siguen este camino, y cada paso deja un archivo versionado:

1. **Definir** las [capas de políticas públicas](research/policy-layers.md)
   y usar el descubrimiento abierto como sensibilidad.
2. **Validar** las cuatro capas principales con dos lectores en 220 casos y
   medir kappa. Los 300 casos del diccionario corresponden a otra evaluación.
3. **Congelar** las capas como `layer_version`, antes de estimar cualquier bando.
4. **Construir** la red por capa y período, y recién entonces aplicar el análisis.

Una vez congelada una versión, no se cambia después de mirar transferencias.
Si hay que corregirla, se crea otra versión y se informan ambas.

### Ficha de clivaje

Un solo análisis, con la misma salida para cada red y período, responde RQ0–RQ3:

| Bloque | Contenido |
|---|---|
| Existencia | Cl1 contra SCM-FT, tamaño de bandos, cobertura |
| Matriz T | Ventaja sobre el nulo por par de temas, con pares evaluables e intervalo |
| Papeles | Organizador, alineado, transversal o indeterminado por tema |
| Coalición | Acuerdo con Cl4 y matriz T dentro de cada coalición |
| Continuidad | Concordancia de bandos con el período anterior en el panel común |

La ficha vive en un módulo (`python/signed_roles/card.py` o su equivalente en
Julia) y produce una tabla larga en `results/<study>/<run>/card.csv`. Las
figuras del paper leen solo de esas tablas.

## 4. Organización del repositorio

### Problemas actuales

- `scripts/` tiene 58 entradas planas que mezclan descarga, construcción,
  análisis de un estudio y figuras.
- `docs/` combina notas del paper de prevalencia, del paper multiplex y de
  dominios fuera de alcance. `docs/research/` mezcla notas y tablas CSV.
- La pregunta aparece en tres lugares (README, roadmap, questions.md) y
  [priorities.md](priorities.md) contradice el roadmap sobre qué va primero.
- No hay un registro único de qué afirmación sostiene cada resultado.

### Estructura objetivo

```
docs/
  spec.md                 este documento
  paper/
    questions.md          pregunta, RQ0–RQ3, criterios (desde research/questions.md)
    claims.md             registro K1–K4 → evidencia
    outline.md            secciones y figuras del manuscrito
  studies/
    chile/                chile-topics, edge-topics, chile-v5, revisión a ciegas
    un/                   vote-replication, un-transfer, persistence, emergence
    scotus/               margins, judicial holdout
    contrast/             birdwatch, movielens, derstandard
  methods/                df4, null-power, power, recovery, robustness, supra
  archive/                finanzas, cerebro, génica, clima, prevalencia, roles
  data.md
scripts/
  data/                   fetch_* y build_*
  studies/<study>/        análisis de cada estudio
  figures/                plot_* del paper
  run_experiment.py
configs/experiments/      un YAML por afirmación y estudio
results/<study>/<run>/    salidas con run.json
```

Tablas pequeñas citadas por una nota pueden quedar junto a ella en
`docs/studies/<study>/tables/`. Todo lo derivado de textos privados queda en
`results/` o `data/interim/`, fuera de git.

### Registro de afirmaciones

`docs/paper/claims.md` tiene una fila por afirmación y una por cada prueba que
la sostiene:

| Campo | Contenido |
|---|---|
| ID | K1…K4, y K2.a, K2.b para pruebas |
| Estado | exploratoria · especificada · evaluada · replicada · descartada |
| Especificación | commit donde se fijó el diseño antes de puntuar |
| Evidencia | nota, YAML, comando y commit del resultado |
| Figura | archivo y panel |
| Amenaza principal | qué la debilitaría y si ya se controló |

El roadmap deja de listar resultados y apunta a este registro. Se mantiene la
práctica actual de commitear la especificación antes de puntuar.

### Convenciones

- Código, nombres de archivos, columnas y paper en inglés. Notas internas en
  español.
- Una nota por estudio con una línea de estado al inicio y enlaces a su
  configuración y resultado.
- Cada resultado del paper sale de `scripts/run_experiment.py` con un YAML.
  Los scripts sueltos son para exploración.
- Una prueba de CI verifica que los enlaces relativos de `docs/` resuelven,
  para que mover archivos no rompa referencias.

## 5. Plan de migración

Primero se ordena la documentación; después se mueve el código, porque
mover scripts cambia los comandos documentados.

| Fase | Fecha objetivo | Entregable | Hecho cuando |
|---|---|---|---|
| F0 | 2026-12-23 | Esta spec acordada con el equipo | Decisiones abiertas resueltas |
| F1 | 2026-12-30 | `docs/paper/`, `claims.md` con K1–K4, `archive/`, chequeo de enlaces en CI | README y roadmap apuntan a la spec y al registro |
| F2 | 2027-01-15 | Capas de Chile validadas y congeladas | kappa informado y `layer_version` publicada internamente |
| F3 | 2027-01-31 | Ficha de clivaje implementada con pruebas en simulación | Recupera los papeles plantados en el sintético |
| F4 | 2027-02-20 | Fichas para Chile, ONU y Corte | K2–K4 con estado evaluado o descartado |
| F5 | 2027-03-12 | Scripts reorganizados, figuras y borrador | Todas las figuras se regeneran desde YAML |

## 6. Decisiones abiertas

1. **Caso principal.** Chile v5 da la novedad temática, y la ONU da votos
   observados sin extracción automática. La propuesta es Chile como caso
   principal y ONU como réplica.
2. **Ventana temporal en Chile.** Cuatrienios (más potencia) o años (más
   resolución alrededor de 2019).
3. **Cuántos temas.** Entre cuatro y diez capas tras la validación. Más capas
   dan una matriz más rica pero menos pares por celda.
4. **Archivar o no** los dominios no políticos de este paper. La propuesta
   es archivarlos y retomarlos en la generalización.
5. **Título.** Si RQ2 sale bien, el título podría nombrar los temas:
   *Which Issues Carry a Political Cleavage? Tracking Structure and
   Evolution in Signed Multilayer Networks.*

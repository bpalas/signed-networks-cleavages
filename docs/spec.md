# Spec · Organización del proyecto y del paper

> Actualizada el 2026-12-26. Título de trabajo:
> **When Polarization Changes, Do the Divides Change Too?**
> Envío: PLOS Complex Systems, número especial COMPLEX NETWORKS 2026, 19-mar-2027.

Este documento fija qué pregunta responde el paper, qué evidencia la sostiene
y cómo se ordena el repositorio para producir esa evidencia. Lo que no aporta
a la pregunta se archiva para el paper de generalización. Las decisiones
abiertas están al final y requieren acuerdo del equipo antes de mover archivos.

## 1. Pregunta principal

**¿Cuando cambia la polarización, cambia también la estructura del conflicto?**

Es el centro del paper desde el 26 de diciembre de 2026. Falta acordarlo con
el equipo.

Un índice de polarización dice cuánto se enfrentan los bandos. No dice si son
los mismos bandos ni cuántos asuntos ordenan. El [ejemplo de cuatro
actores](research/cleavage.md) muestra tres historias distintas con el mismo
índice. Por eso el paper sigue tres dimensiones por separado.

| Dimensión | Qué es | Cómo se mide |
|---|---|---|
| **Intensidad** | Cuánto se enfrentan los bandos | Puntos más de acuerdo dentro de un bando que entre bandos |
| **Identidad** | Quiénes forman cada bando | Qué parte de la división de una fecha explican los bandos de la otra |
| **Transversalidad** | Cuántos asuntos organiza la misma división | Lo mismo, entre dos temas de la misma fecha |

Las dos primeras forman la matriz.

| | Bandos estables | Bandos cambiantes |
|---|---|---|
| **Intensidad estable** | Persistencia | Realineamiento |
| **Intensidad cambiante** | Activación o debilitamiento | Transformación conjunta |

**Qué cuenta como estable.** La intensidad queda entre 0,80 y 1,25 veces la
anterior. Los bandos conservan al menos el 80 % de la división. En ambos casos
todo el intervalo del 90 % tiene que quedar dentro del margen. Si lo cruza, el
caso queda **sin decidir** y se informa así. El intervalo de la intensidad
incluye el error y el vaivén normal de los asuntos.

**Qué dice cada respuesta.** Si los bandos siguen cuando la intensidad cambia,
un alza de polarización es el mismo conflicto con más fuerza. Si cambian a la
vez, el índice compara conflictos distintos. Las dos respuestas sirven.

### Qué se ve hasta ahora

Todo es exploratorio, con datos que ya estaban abiertos. Viene del experimento
10, que va en la rama `research/01c-derstandard`.

La intensidad también se mueve porque se votan otros asuntos. Ese vaivén se mide
entre la primera y la segunda mitad de un mismo período, y se suma al error. Un
**cambio seguro de intensidad** es uno que supera las dos cosas. Las casillas de
la matriz piden más: que el cambio quede fuera de todo el margen.

- **Senado de EE. UU., 1789–1989.** Hay 25 cambios seguros de intensidad en 99
  pasos entre congresos. En ellos queda en promedio el 90 % de la división (87 a
  93). Los bandos siguen con seguridad en 17 y no se puede decidir en 8.
- **Foro de DerStandard, 2013–2022.** La respuesta sigue abierta. Solo hay 8 en 40
  pasos entre años, y queda el 84 % (80 a 92). Los bandos siguen en 2, no se
  puede decidir en 5 y cambian en 1. La pérdida se concentra en dos años, 2015-16
  y 2021-22.
- **Los bandos se pierden donde la división es débil.** En el tercio de pasos que
  empieza con menos intensidad queda el 79 % en el Senado y el 82 % en el foro.
  En el tercio que empieza con más, el 95 % y el 91 %. En el Senado casi no se ve
  desde 1933.
- **También se pierden con los años.** Con los mismos senadores queda el 93 % a
  los 2 años y el 82 % a los 8. Pasa aunque la intensidad sea parecida. En el
  foro queda la mitad a los seis años, en promedio de cinco temas. Pueden
  cambiar los bandos, o los asuntos que se votan.
- **Hay al menos un caso seguro en cada casilla**, pero la mayoría de los cambios
  sueltos queda sin decidir. La respuesta sale del conjunto.
- **La ONU, la prensa chilena, el Parlamento Europeo y Birdwatch no deciden.**
  Les falta precisión o les faltan cambios.

### Subpreguntas

- **RQ0 · Existencia.** ¿Hay dos bandos más allá de lo que explican los grados y
  la proporción de signos? (Cl1 contra SCM-FT.) Un período sin división sale del
  resto del análisis y se informa.
- **RQ1 · Central.** Cuando cambia la intensidad, ¿cambian los bandos?
- **RQ2 · Dónde se pierden.** ¿Se pierden más los bandos donde la división es
  débil, y se acumula esa pérdida con los años?
- **RQ3 · Transversalidad.** ¿La misma división organiza más o menos asuntos
  cuando cambian las otras dos dimensiones? Aquí entran la matriz T[i, j], que
  es la ventaja sobre el nulo del eje aprendido solo con el tema *i* al predecir
  el tema *j*, y el contraste con la coalición (Cl4).

RQ1 y RQ2 corresponden a C2 en las [preguntas y
criterios](research/questions.md). RQ3 corresponde a C1.

### Afirmaciones candidatas del paper

Cada afirmación tiene una figura, una configuración reproducible y una nota.
El estado se lleva en `docs/paper/claims.md` (sección 4).

| ID | Afirmación | Caso principal | Réplica o control | Qué la haría caer | Estado actual |
|---|---|---|---|---|---|
| K1 | Intensidad e identidad se miden por separado, sin que el ruido ni el vaivén de los asuntos fabriquen cambios | Simulación | Mitades de un mismo período, en el Senado y el foro | Más de un 10 % de falsos cambios donde nada cambia | Exploratoria: 3 falsos en 133 por ruido, y un 9 % y un 7 % por los asuntos |
| K2 | Cuando cambia la intensidad, los bandos se conservan en lo principal | Senado y foro | Cámara de Representantes, sin abrir | Que en esos cambios quede menos del 80 % de la división | Exploratoria. Clara en el Senado y abierta en el foro. Protocolo escrito, sin sellar |
| K3 | Los bandos se pierden donde la división es débil, y con los años | Senado y foro | Cámara de Representantes | Que las divisiones débiles conserven tanto como las fuertes, o que a los 8 años quede lo mismo que a los 2 | Exploratoria. Lo primero casi no se ve en el Senado desde 1933, y dentro de cada tema del foro no es seguro |
| K4 | La transversalidad no se deduce de las otras dos | Foro: las divisiones sobre política interna e internacional pasan de compartir el 30 % al 80 % cuando sube la intensidad de la primera. Siguen unidas mientras baja, hasta 2021-22, cuando comparten el 56 % | Chile con temas validados, ONU por asunto | Que suba y baje siempre con la intensidad | Un solo caso |

Las afirmaciones anteriores sobre temas y coalición pasan a ser pruebas de K4.

### Clivaje y división persistente

El paper usa **clivaje** solo cuando una misma división cumple la
[definición](research/cleavage.md): antagónica, común a varios asuntos y
sostenida en el tiempo. Si además coincide con grupos externos, es un clivaje
anclado. Donde falte esa evidencia se escribe **división persistente**
(*persistent divide*). Los usuarios de un foro son el ejemplo claro.

### Qué se agrega a lo que ya se sabe

- **Que intensidad y composición pueden cambiar por separado no es nuevo.**
  Matias y Miele avisan que un modelo no puede dejar variar a la vez los grupos
  y sus conexiones sin un supuesto más
  ([2017, §2.2](https://arxiv.org/abs/1506.07464)). Aquí se comparan relaciones
  entre las mismas personas, así que no hace falta emparejar grupos.
- **El foro ya tiene un estudio de antagonismo y alineación entre temas**, con
  bandos fijos durante todo el período
  ([Fraxanet et al., 2024](https://doi.org/10.1093/pnasnexus/pgae276)). Falta
  medir si los bandos cambian.
- **El Congreso no trae un hallazgo histórico nuevo.** Poole y Rosenthal ya
  concluyen que su gran cambio de estructura ocurre a comienzos de la década de
  1850 ([resumen](https://www.taylorfrancis.com/chapters/mono/10.4324/9780203789223-5/party-realignment-congress-keith-poole-howard-rosenthal)).
  Sirve para probar el medidor donde la respuesta se conoce.
- **Lo nuevo sería** medir las dos cosas con la misma regla y su error, con un
  control en que nada cambia, en redes con partidos y sin ellos. Antes de
  afirmarlo hay que leer completos los trabajos que hasta ahora solo se vieron
  en resumen.

### Esqueleto del manuscrito

| Parte | Contenido | Figura |
|---|---|---|
| 1 · Introducción | Mismo índice, historias distintas. La matriz. | Tres historias y cuatro casillas |
| 2 · Medida | Intensidad e identidad con el error de las personas y los días | Simulación y mitades de un mismo período |
| 3 · Cuando cambia la intensidad | K2 en el Senado, el foro y la Cámara | Cada paso en la matriz |
| 4 · Dónde se pierden los bandos | K3 | Cuánto queda según la intensidad y según los años |
| 5 · Transversalidad | K4 | El foro, año por año |
| 6 · Discusión | Qué puede y qué no puede decir un índice de polarización | |

## 2. Alcance

| Red | Papel en el paper |
|---|---|
| Senado de EE. UU., 1789–1989 | Ensayo y prueba del medidor, porque su historia se conoce |
| DerStandard, 2013–2022 | Caso sin partidos: votos entre lectores, por tema |
| Cámara de Representantes, 1789–2024 | Reserva para confirmar K2 y K3. No se ha descargado |
| Chile v5 | Caso de transversalidad cuando sus temas estén validados. Hoy no decide la matriz |
| ONU, Parlamento Europeo, Corte Suprema | Contexto y transferencia entre asuntos |
| Birdwatch y MovieLens | Contraste fuera de la política |

**Fuera del paper, archivado para la generalización.** Finanzas, regulación
génica, cerebro, clima, juegos, prevalencia en Netzschleuder y roles de nodos.
Ese trabajo se conserva y se reutiliza cuando el método se exprese para
capas y nodos arbitrarios. [priorities.md](priorities.md) queda reemplazado
por esta sección.

**También fuera del centro.** [The Predictive Memory of Social
Conflict](research/predictive-memory.md) queda como prueba de alcance. Conserva
sus reglas y su resultado.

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

### Ficha de una división

Un solo análisis, con la misma salida para cada red, responde RQ0–RQ3:

| Bloque | Contenido |
|---|---|
| Existencia | Cl1 contra SCM-FT, tamaño de bandos, cobertura |
| Intensidad | Valor por período y cambio entre dos fechas, con intervalo |
| Identidad | Parte de la división que queda en la otra fecha, con las mismas personas |
| Casilla | Una de las cuatro, o sin decidir |
| Transversalidad | Parte que comparten dos temas y matriz T, con pares evaluables e intervalo |
| Control | Las mismas medidas entre dos mitades de un período: una por el ruido, otra por los asuntos |

Intensidad, identidad, casilla y control ya están programados y probados en
`scripts/divides.py`, en la rama `research/01c-derstandard`. Las figuras del
paper leen solo de sus tablas.

## 4. Organización del repositorio

### Problemas actuales

- `scripts/` tiene más de 70 entradas planas que mezclan descarga, construcción,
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

## 5. Calendario

Primero va la respuesta a la pregunta central. Ordenar el repositorio no la
bloquea. La documentación se ordena antes que el código, porque mover scripts
cambia los comandos documentados.

| Fase | Fecha objetivo | Entregable | Hecho cuando |
|---|---|---|---|
| F0 | 2027-01-08 | Pregunta, margen y protocolo acordados con el equipo | Decisiones 1 a 4 resueltas y protocolo sellado en un commit |
| F1 | 2027-01-15 | Cámara de Representantes abierta una sola vez | Resultado escrito, sea cual sea |
| F2 | 2027-01-31 | Simulaciones, figuras definitivas y lectura completa de los antecedentes | Todas las figuras se regeneran con un comando |
| F3 | 2027-02-15 | Métodos y resultados escritos. `claims.md` con K1–K4 | Cada afirmación apunta a su evidencia |
| F4 | 2027-03-05 | Borrador completo para el equipo | |
| F5 | 2027-03-19 | Envío | |

Las capas de Chile se validan en paralelo solo si el equipo decide intentarlo
(decisión 2). `docs/paper/`, `archive/` y el chequeo de enlaces en CI pueden
avanzar cuando no quiten tiempo a F1–F3. Reorganizar los scripts queda para
después del envío.

## 6. Decisiones abiertas

1. **La pregunta y la matriz.** Son el centro desde el 26 de diciembre de 2026.
   Falta el acuerdo del equipo.
2. **Papel de Chile.** Era el caso principal. Con esta pregunta no lo puede ser
   todavía: de 25 cambios medidos en la prensa, ninguno se puede clasificar con
   seguridad. La propuesta es intentar la validación de sus temas hasta el 31 de
   enero. Si se logra, queda como caso de transversalidad. Si no, sale de este
   paper. La propuesta del 22 de diciembre, en la rama `docs/paper-focus`, ponía
   a Chile en el centro y dejaba fuera a DerStandard. Esta la reemplaza si el
   equipo está de acuerdo.
3. **Título.** *When Polarization Changes, Do the Divides Change Too?* La
   propuesta de Martín era *Tracking the Structure and Evolution of Political
   Cleavages in Signed Networks*.
4. **El margen de «estable».** De 0,80 a 1,25 es una elección. Se puede discutir
   hasta sellar el protocolo, no después.
5. **Otra confirmación.** La Cámara comparte país e historia con el Senado. Un
   segundo contexto, sin abrir y con decisiones repetidas, haría más fuerte K2.
6. **Archivar o no** los dominios no políticos de este paper. La propuesta es
   archivarlos y retomarlos en la generalización.

# Spec · Organización del proyecto y del paper

> Borrador 2026-12-22, pendiente de acuerdo con el equipo. Título tentativo (propuesta de Martín):
> **Tracking the Structure and Evolution of Political Cleavages in Signed Networks.**
> Envío: PLOS Complex Systems, número especial COMPLEX NETWORKS 2026, 19-mar-2027.

Este documento fija qué pregunta responde el paper, qué evidencia la sostiene
y cómo se ordena el repositorio para producir esa evidencia. Lo que no aporta
a la pregunta se archiva para el paper de generalización. Las decisiones
abiertas están al final y requieren acuerdo del equipo antes de mover archivos.

## 1. Pregunta principal

**¿Cuándo los conflictos sobre distintos temas dividen a los mismos actores
en los mismos dos bandos, qué temas sostienen esa división y cómo cambia en
el tiempo?**

En inglés, para el paper:

> *When do conflicts over different issues split the same actors into the same
> two camps, which issues carry that split, and how does it change over time?*

Cada término del título cumple una función en el diseño del estudio.

| Título | Pregunta | Qué se mide | Pregunta del roadmap |
|---|---|---|---|
| *Structure* | ¿Existe un eje común y qué temas lo sostienen? | Antagonismo contra el nulo, transferencia entre temas reservados y papel de cada tema | C1 |
| *Evolution* | ¿Emerge, persiste, se reorganiza o se disuelve? | Transferencia del pasado al presente y continuidad de bandos en un panel común | C2 |
| *Tracking* | ¿Cuándo podemos afirmarlo con los datos disponibles? | Potencia y casos indeterminados | M1–M4 |

### Qué agrega frente a medir polarización

[Fraxanet et al. (2024)](https://osf.io/ey5ct/) miden cuánto antagonismo hay
y cuánto se alinea con una división. Aquí se pregunta si esa división es un
clivaje, con cuatro condiciones que pueden fallar por separado ([DF4](df4.md)):
antagonismo (Cl1), alineación entre temas (Cl2), persistencia (Cl3) y anclaje
en grupos externos (Cl4). El aporte propuesto es evaluar los bandos en temas y
períodos que no se usaron para estimarlos, y comparar los cambios de lado con
los que produciría el solo error de estimación.

### Subpreguntas

- **RQ0 · Antagonismo.** En cada período, ¿una bipartición explica los signos
  mejor de lo esperable por azar? Aplicar Cl1 de [DF4](df4.md) repitiendo
  la detección al permutar signos. Si se usa SCM-FT como sensibilidad,
  registrar qué conserva y presentar ambos resultados por separado.
  Para RQ1, calcular el diagnóstico en entrenamiento y reservar los signos
  de prueba hasta congelar la partición. Mantener todas las ventanas
  en la serie, incluidas las de evidencia insuficiente, para poder estudiar
  emergencia y disolución.
- **RQ1 · Estructura por temas.** ¿Una misma bipartición anticipa los signos
  de varios temas reservados? ¿Qué temas aportan información sobre los demás?
- **RQ2 · Más allá de la coalición.** Medir el anclaje en coaliciones (Cl4).
  Comparar el eje y la división por coalición sobre las mismas parejas
  reservadas. Repetir RQ1 dentro de cada bloque con cobertura suficiente.
  La transferencia interna sugiere estructura adicional. Establecer un
  clivaje propio requiere además evidencia de persistencia.
- **RQ3 · Evolución.** Separar la continuidad de posiciones en el panel común,
  la predicción desde el período anterior y el cambio de las transferencias
  entre temas. Comparar parejas recurrentes y ausentes del entrenamiento
  anterior frente a las [frecuencias por actor](research/status.md).
  Para interpretar una transición, comprobar la cobertura y la recuperación
  dentro de cada tema a ambos lados del cambio ([criterios de C2](research/questions.md)).

### Cómo evaluar RQ1

**Prueba principal de eje común.** Reservar dos temas y retirar del ajuste
todas las unidades que contribuyen a cualquiera de ellos. Estimar una sola
partición con el resto y congelarla. En el panel común, informar por tema
el acierto balanceado menos su media bajo el nulo de la fuente, en puntos
porcentuales. Exigir ventaja positiva en ambos. Seguir la [prueba conjunta](research/joint.md)
con el mayor de los dos valores p y corrección de Holm si se prueban varios
pares. Fijar antes la familia de comparaciones, el nivel y el nulo por fuente.
Una pareja exitosa aporta evidencia para esos dos temas. Junto con el
antagonismo identifica un eje candidato. Para hablar de clivaje se requiere
además persistencia.

**Diagnóstico del papel de cada tema.** En la matriz dirigida `T[i,j]`,
aprender el eje solo en *i* y medir su ventaja en *j* con igual presupuesto
de pares y unidades disjuntas. Una columna alta puede combinar predicciones
de ejes distintos. Para medir alineación, estimar por separado `A[j]` con
todos los temas salvo *j* y evaluar en *j*. Los papeles pueden coexistir.

- **Organizador.** Su fila muestra transferencia hacia varios temas.
- **Alineado.** El eje del resto predice sus signos según `A[j]`.
- **Transversal.** Hay antagonismo y recuperación propios, pero los límites
  superiores de la transferencia en ambas direcciones quedan por debajo
  de la ventaja mínima relevante en las comparaciones previstas.

Fijar en simulación la ventaja mínima relevante, la cobertura y el número
de destinos exigidos antes de clasificar temas. Si faltan datos, potencia o
alguno de los signos, marcar el diagnóstico como **indeterminado**. Un
resultado no significativo por sí solo deja abierta la transversalidad.

### Afirmaciones candidatas del paper

Esta tabla resume el punto de partida. En F1 el estado pasará al registro
propuesto en la sección 4. El [estado actual](research/status.md) indica
qué experimentos se pueden retomar.

| ID | Afirmación | Caso principal | Réplica o contraste | Estado actual |
|---|---|---|---|---|
| K1 | La transferencia conjunta y la recuperación individual permiten distinguir un eje común, conflictos cruzados e información insuficiente | Simulación pareada | Senado de EE. UU. y ONU | Exploratoria |
| K2 | En Chile hay un eje común entre temas, y los temas no lo sostienen por igual | Chile v5, 2014–2025 | Senado por área legislativa y ONU por asunto | [Piloto por titulares](research/chile-v5.md) en previsión y seguridad. Faltan capas validadas y matriz completa |
| K3 | El eje anticipa el período siguiente, y los cambios de lado superan los que produce el error de estimación | Chile entre cuatrienios | Senado por congreso | Exploratoria ([PR 12](https://github.com/bpalas/signed-networks-cleavages/pull/12)). Falta descartar efectos de cobertura |
| K4 | La organización por temas no se reduce a la coalición | Chile con coalición como Cl4 | Senado con partido | Pendiente |

El cambio en el papel de cada tema, que antes era K3, queda como análisis
secundario de K2 y K3. Exige más datos por tema y período que el eje común.

### Esqueleto del manuscrito

| Sección | Contenido | Sostiene | Figura o tabla |
|---|---|---|---|
| 1. Introducción | Por qué polarización y clivaje son preguntas distintas | Pregunta principal | |
| 2. Definición | Antagonismo, alineación, persistencia y anclaje | RQ0–RQ3 | Tabla de condiciones y nulos |
| 3. Método | Estimación de bandos, temas reservados y nulos | K1 | Esquema del diseño |
| 4. Simulaciones | Cuándo se detecta un clivaje y cuándo faltan datos | K1 | Potencia y falsos positivos |
| 5. Chile | Qué temas comparten el eje y cómo cambia | K2, K3, K4 | Mapa de temas por período. Cambios de lado frente al eje estable |
| 6. Réplica y contraste | Senado y ONU | K1–K4 según cobertura | Ficha por red |
| 7. Discusión | Sesgo de prensa, errores de extracción y límites | | |

## 2. Alcance

Entran redes longitudinales con signo entre actores políticos, donde el
concepto de clivaje tiene sentido y los conflictos se pueden separar por tema.

| Red | Papel | Por qué entra | Qué falta |
|---|---|---|---|
| Chile v5 | Caso principal | Doce años, temas e incluye actores que no votan | Capas validadas y revisión de signos |
| Senado de EE. UU. (Voteview) | Réplica | Votos observados y partido como referencia externa. En los congresos 115–117 [supera el nulo con márgenes fijos](https://github.com/bpalas/signed-networks-cleavages/blob/6cc3ddd37cc2131aab46259e3b101b546712bf97/docs/research/cl2-conditional.md) | Las dos capas actuales son tipos de trámite. Vincular votaciones a áreas legislativas y ampliar los congresos |
| Asamblea General de la ONU | Contraste | Asuntos y varias décadas. En conjunto [no supera ese mismo nulo](https://github.com/bpalas/signed-networks-cleavages/blob/6cc3ddd37cc2131aab46259e3b101b546712bf97/docs/research/cl2-conditional.md) | Fijar antes la codificación de abstenciones y el centrado |
| Corte Suprema de EE. UU. | Opcional | Temas y [transferencia en dos composiciones](research/margins.md) | Solo nueve jueces por período. Entra si no retrasa las otras tres |
| Simulaciones | Control | Se conoce la respuesta correcta | Reproducir la cobertura y el recambio de Chile |

Si la vinculación del Senado a áreas legislativas no alcanza cobertura
suficiente antes del 15 de enero, usarlo para antagonismo, persistencia y
anclaje. En ese caso no presentarlo como réplica de la alineación entre temas.

**Fuera del paper.** Birdwatch, MovieLens, DerStandard, Bitcoin, Reddit,
finanzas, regulación génica, cerebro, clima, juegos, prevalencia en
Netzschleuder y roles de nodos. Sus notas se conservan para la generalización.
Esta sección reemplaza a [priorities.md](priorities.md) y a la propuesta de
redes de [datasets.md](datasets.md).

**Código.** Pausar la migración a Rust hasta el envío. Conservar lo que ya
produce resultados citados y no abrir componentes nuevos.

**Regla para el futuro.** El método se escribe en vocabulario general (nodos,
capas, períodos) y la política entra como instancia. Así la generalización
cambia los datos y la interpretación, no el código.

### Un solo análisis principal

El repositorio usa hoy dos detectores y dos medidas de acierto. Para el paper
se propone fijar una combinación principal y dejar la otra como sensibilidad.

| Decisión | Principal | Sensibilidad |
|---|---|---|
| Estimación de bandos | [Eje espectral del piloto](../scripts/chile_v5.py) | PCD |
| Medida | Acierto balanceado menos la media del nulo | Align de la tesis |
| Nulo de transferencia | Permutar bandos dentro de estratos de actividad y fracción positiva | Márgenes o grados con signo fijos |

El protocolo de Chile está en desarrollo en la rama `research/b2-evidence`.
Fijar la combinación antes de evaluar las capas validadas y aplicarla a todas
las redes. Informar ambos resultados cuando no coincidan.

## 3. Unidad de análisis y contrato de datos

Guardar la pertenencia a la unidad original hasta separar entrenamiento y
prueba. El [contrato vigente](../shared/schema.md) admite una fila por
`(u, v, t, topic)` en `topics.arrow`. Dos artículos sobre la misma pareja
pueden terminar en esa fila y perder su identidad.

**Propuesta de tabla previa a la agregación.** Conservar cada contribución
con actores, período, tema, signo y peso, además de estos campos.

| Columna | Tipo | Regla |
|---|---|---|
| `unit` | String | Identificador estable en la fuente, compartido por todas las contribuciones del mismo artículo, resolución, caso, nota o película |
| `layer_version` | String | Identificador de la versión congelada de capas |

Separar unidades completas antes de proyectar votos o agregar aristas.
Si un artículo aporta a un tema de prueba y a otro de entrenamiento,
excluir el artículo entero del ajuste. Verificar que la intersección de
identificadores entre particiones esté vacía. Agregar por separado para
cada partición y versión, conservando el esquema actual de `topics.arrow`.

### Capas de Chile

1. **Elegir las capas principales.** Preferir etiquetas por cita con un esquema
   externo de categorías, asignadas sin ver nombres ni signos. La cita dice de
   qué trata la relación. El titular describe el artículo completo.
2. **Usar los temas abiertos como robustez.** Los grupos con
   [nombres enmascarados](research/edge-topics.md) dejan sin tema a la mayoría
   de los documentos. Sirven para comprobar si el resultado depende del
   esquema. El ajuste con todos los años es exploratorio.
3. **Validar** las capas en una muestra independiente con dos lectores,
   categorías comunes y reglas de adjudicación. Informar acuerdo y kappa antes
   de conciliar, además de cobertura y errores por tema. Mantener separadas la
   [lectura de 100 extractos](research/topic-pilot.md) y la
   [muestra de 300 casos](research/chile-topics.md#revisión-a-ciegas), que
   evalúan métodos distintos.
4. **Congelar** las reglas y el modelo como `layer_version` antes de estimar
   los bandos. Construir la red por capa y período tras separar las unidades.

Si no hay etiquetas por cita disponibles a mediados de enero, usar los temas
por titular del [piloto](research/chile-v5.md) y declarar ese límite.

Una vez congelada una versión, no se cambia después de mirar transferencias.
Si hay que corregirla, se crea otra versión y se informan ambas.

### Ficha de clivaje

La ficha propuesta resume RQ0–RQ3 por red, período y transición.

| Bloque | Contenido |
|---|---|
| Existencia | Cl1 con permutación de signos, tamaño de bandos, cobertura y sensibilidad a SCM-FT si se evalúa |
| Eje común | Temas reservados, ventaja por tema, panel común y prueba conjunta ajustada |
| Matriz T y alineación A | Ventaja por par de temas y del resto hacia cada tema, con pares evaluables e intervalo |
| Papeles | Organizador, alineado, transversal o indeterminado por tema |
| Coalición | Acuerdo con Cl4 y matriz T dentro de cada coalición |
| Continuidad | Concordancia en el panel común y acierto del eje anterior en parejas recurrentes y nuevas |

La ficha se implementaría en un módulo (`python/signed_roles/card.py` o su equivalente en
Julia) y produciría una tabla larga en `results/<study>/<run>/card.csv`. Las
figuras del paper leen solo de esas tablas.

## 4. Organización del repositorio

### Punto de partida

- `scripts/` tiene entradas planas que mezclan descarga, construcción,
  análisis de un estudio y figuras.
- `docs/` combina notas del paper de prevalencia, del paper multiplex y de
  dominios fuera de alcance. `docs/research/` mezcla notas y tablas CSV.
- El [roadmap](roadmap.md) reúne los estudios y el [mapa de preguntas](research/questions.md)
  define criterios de evidencia. Esta spec delimita el artículo.
- No hay un registro único de qué afirmación sostiene cada resultado.

### Estructura objetivo (pendiente de acuerdo)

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
    senate/               perfil DF4, capas por área legislativa
    scotus/               margins, judicial holdout (opcional)
  methods/                df4, null-power, power, recovery, robustness, supra
  archive/                birdwatch, movielens, derstandard, finanzas, cerebro, génica, clima, prevalencia, roles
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

`docs/paper/claims.md` tendrá una fila por afirmación y una por cada prueba que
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

### Convenciones propuestas para la migración

- Código, nombres de archivos, columnas y paper en inglés. Notas internas en
  español.
- Una nota por estudio con una línea de estado al inicio y enlaces a su
  configuración y resultado.
- Cada resultado del paper sale de `scripts/run_experiment.py` con un YAML.
  Los scripts sueltos son para exploración.
- Una prueba de CI verifica que los enlaces relativos de `docs/` resuelven,
  para que mover archivos no rompa referencias.

## 5. Calendario

Las fechas siguen el envío del 19 de marzo. Primero se integran los PR
abiertos y se ordena la documentación. Mover scripts cambia los comandos
documentados, por lo que se deja para el final y solo si no retrasa el borrador.

| Fase | Fecha objetivo | Entregable | Hecho cuando |
|---|---|---|---|
| F0 | 2027-01-08 | Foco, redes y estructura acordados con el equipo | Decisiones abiertas resueltas |
| F1 | 2027-01-08 | PR abiertos integrados o cerrados, `claims.md` con K1–K4 y chequeo de enlaces en CI | `main` contiene toda la evidencia citada aquí |
| F2 | 2027-01-15 | Capas de Chile y análisis principal fijados. Cobertura del Senado por área revisada | `layer_version` congelada, kappa informado y configuración en YAML |
| F3 | 2027-01-31 | Ficha de clivaje probada en simulación | Recupera los escenarios plantados y controla falsos positivos |
| F4 | 2027-02-15 | Fichas para Chile, Senado y ONU | K1–K4 con estado evaluado o descartado |
| F5 | 2027-03-05 | Borrador completo y figuras | Todas las figuras se regeneran desde YAML |
| F6 | 2027-03-19 | Envío | Revisión de coautores incorporada |

## 6. Decisiones abiertas

1. **Redes.** La propuesta es Chile como caso principal, Senado como réplica y
   ONU como contraste. La Corte Suprema queda opcional.
2. **Capas principales de Chile.** Qué etiquetas por cita se pueden usar y
   quiénes hacen la validación humana.
3. **Análisis principal.** Confirmar eje espectral y acierto balanceado, con
   PCD y Align como sensibilidad.
4. **Ventana temporal en Chile.** Cuatrienios (más potencia) o años (más
   resolución alrededor de 2019).
5. **Cuántos temas.** Entre cuatro y diez capas tras la validación. Más capas
   dan una matriz más rica pero menos pares por celda.
6. **Publicación de agregados.** Acordar con quien provee los datos de Chile v5
   qué conteos y resultados pueden estar en un repositorio público.
7. **Título.** Mantener el tentativo o nombrar los temas.
   *Which Issues Carry a Political Cleavage? Tracking Structure and
   Evolution in Signed Multilayer Networks.*

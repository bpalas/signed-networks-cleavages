# DF4: la definición de clivaje de la tesis, fuera de la política

La tesis (`tesis-msc-datascience`, Cap. 3, Definición DF4) llama clivaje a una
bipartición de una red con signo que es:

| Cláusula | Elemento teórico | Indicador | Nulo |
|---|---|---|---|
| Cl1 Antagónica | Estructural (la red misma) | POL_e, CC+ y CC- de la bipartición de PCD | Signos permutados entre aristas y PCD re-ejecutado (nulo de procedimiento) |
| Cl2 Alineada | Normativo (*constraint*) | Align_T con la bipartición estimada sin el tema T | Signos permutados dentro del tema |
| Cl3 Persistente | Temporal (congelación) | r = \|corr(v1_t, v1_t+1)\| y acuerdo de bloque | Signos permutados en cada periodo |
| Cl4 Anclada | Organizacional (bloques) | Concordancia de la bipartición con grupos externos | Etiquetas de grupo permutadas entre nodos |

El veredicto es gradual. Solo Cl1 es polarización estructural; Cl1 y Cl3, un
clivaje débil; de Cl1 a Cl3, un clivaje; las cuatro, un clivaje anclado. Este
repo aplica la misma definición, con el mismo detector y los mismos nulos, a
redes de otros campos. La política es el caso de calibración.

## Cómo se corre

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/df4.yaml
```

1. `scripts/build_annotations.py` escribe los archivos complementarios que
   una red necesita para Cl2 y Cl4: `<id>.groups.arrow` y `<id>.topics.arrow`.
   El formato está en `shared/schema.md`.
2. `julia/df4.jl <out.csv> <red.edges.arrow>...` prueba cada cláusula que la
   red permite. Escribe una fila por unidad (periodo, transición o tema) y
   estadístico: valor observado, media y desviación del nulo, p empírico
   unilateral, nulo usado y réplicas.
3. `scripts/df4.py <outdir> <csv>...` aplica Benjamini-Hochberg dentro de
   cada red, cláusula y estadístico, y escribe `df4_units.csv`,
   `df4_clauses.csv` y `df4_verdicts.csv`.

Una cláusula se cumple cuando al menos la mitad de sus unidades tiene
q < 0,05. En Cl3, una transición cuenta solo si pasan r y el acuerdo de
bloque.

Una cláusula queda `n/e` (no evaluable) cuando la red no tiene los datos:
- Cl2 necesita temas.
- Cl3 necesita al menos dos periodos con nodos en común.
- Cl4 necesita al menos dos grupos externos con cinco miembros asignados.

En la tabla de veredictos:
- `level` es el escalón alcanzado.
- `ceiling` es el escalón más alto que permiten las cláusulas evaluables: una
  red estática no puede pasar de polarización estructural.
- `beyond_ladder` lista las cláusulas que se cumplen por encima de un
  escalón fallido o faltante.

Código:
- Cláusulas: `julia/SignedRoles/src/df4.jl`.
- Lectura de archivos complementarios: `annotations.jl`.
- Veredicto: `python/signed_roles/df4.py`.
- Grupos y temas: `python/signed_roles/builders/annotations.py`.
- Tests: `julia/SignedRoles/test/df4.jl` y `tests/test_df4.py`.

## Qué cambia respecto de la tesis, y por qué

La tesis trabaja con una red de unos 150 actores, con etiquetas de bloque y
temas asignados por LLM. Las otras redes difieren en tamaño, en los datos que
traen y en sus grupos, así que hicieron falta cinco decisiones:

- **β de PCD = 1/n.** El umbral de entrada a un bloque crece con β por su
  tamaño (D14 de la tesis). Un β fijo que funciona con 150 nodos vacía o
  llena los bloques de una red de 10 o de 3.000. PCD usa α = 1 y 5 reinicios
  aleatorios, más uno desde el signo del primer vector propio.
- **Concordancia con más de dos grupos.** Cada grupo se asigna al lado donde
  está la mayoría de sus miembros, usando ambos lados. Con dos grupos es
  exactamente la concordancia con la mejor orientación de la tesis. Con
  alianzas o partidos permite que varios grupos compartan un lado.
- **Temas de un solo signo.** Permutar signos dentro de un tema cuyas aristas
  tienen todas el mismo signo (los mensajes en Travian) no lo cambia, y el
  nulo queda degenerado. En esos temas se permutan los lados de los nodos
  asignados. La columna `null` registra cuál se usó.
- **Tema que concentra un signo.** Si al sacar el tema T el resto de la red
  queda con un solo signo (los ataques en Travian son todas las negativas),
  no hay antagonismo con qué estimar el eje sin T, y el tema queda sin
  evaluar.
- **Menos réplicas en redes grandes.** Sobre 500 nodos activos, todos los
  nulos usan 50 réplicas en vez de 200 (PCD) y 1.000 (permutaciones). El p
  mínimo pasa a ser 1/51.
- **Mayoría de unidades.** La tesis lee Cl1 y Cl4 semestre a semestre. Para
  un veredicto por red, la cláusula se cumple cuando la mayoría de sus
  unidades pasa después de BH.

La tesis reporta además otros controles:
- CC+ y CC-: aquí se escriben en la salida.
- El nulo de recableado que conserva los grados con signo: falta portarlo.
- Los rezagos k > 1 de la persistencia: falta portarlos.
- La permutación de etiquetas de tema que gradúa los temas: falta portarla.

## Redes y cláusulas que permiten

| Red | Cl1 | Cl2 | Cl3 | Cl4 |
|---|---|---|---|---|
| Senado EE.UU., votaciones nominales (Voteview, 110 congresos) | sí | sin temas | sí | `party_code` de cada senador en cada congreso |
| Travian semanal y 30 días | sí | capas de ataque, mensaje y comercio | solo la semanal | comunidad el último día de cada periodo [verificar que son alianzas] |
| senate-108, slovene, convote | sí | no | solo convote | no |
| Controles plantados | sí | no | solo el temporal | no |

El co-patrocinio del Senado queda fuera de Cl3 y Cl4. Casi ningún senador
tiene etiqueta de nodo, así que los nodos no se enlazan entre congresos.

En Travian, los signos salen de las mismas interacciones que las capas:
mensajes y comercio son positivos, ataques negativos. Las comunidades vienen
de un archivo aparte, así que Cl4 no es circular. Pero los miembros de una
comunidad se escriben más entre ellos, así que parte de la concordancia se
espera solo por contacto.

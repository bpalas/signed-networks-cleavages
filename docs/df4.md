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

La [propuesta para el manuscrito](research/cleavage.md) exige seguir una misma
división entre pruebas. Distingue el anclaje de la [ganancia predictiva
condicional](research/cleavage-memory.md). Los veredictos históricos de DF4
y su código conservan las reglas que siguen.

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

Las dos corridas completas (`df4` y `df4-fields`) tardan unos 2,5 minutos en
12 núcleos. Para revisar el pipeline antes está
`configs/experiments/df4-quick.yaml`, con 50 réplicas de PCD y 200
permutaciones. Sirve para leer los estadísticos, no los veredictos: con tan
pocas réplicas casi ninguna unidad sobrevive a BH.

### Velocidad

- Las réplicas de cada nulo corren en hilos de Julia. Cada réplica usa su
  propia semilla, sacada en orden de la semilla del nulo, así que el
  resultado no depende del número de hilos.
- BLAS usa un solo hilo. Con varios procesos en paralelo, sus hilos se
  pisaban con los de Julia y la corrida era entre 50 y 75 veces más lenta.
- El runner reparte los núcleos entre los pasos Julia de un grupo paralelo, y
  registra en `run.json` los hilos de cada paso y su tiempo real.
- El vector propio líder se calcula con Krylov sobre 100 nodos. Da lo mismo
  que la descomposición completa (diferencia del orden de 1e-15) y es unas
  250 veces más rápido en la red de clima.
- **Parada temprana** (Besag y Clifford 1991 [verificar]). Con `DF4_SEQ_H = h`,
  las réplicas de una unidad paran en cuanto h de ellas igualan o superan al
  valor observado. Ese p sigue siendo válido. Solo se recortan las unidades
  que no van a pasar, y la columna `reps` registra cuántas réplicas se
  usaron. En Cl1 decide POL_e. En Cl3 se para cuando todas las transiciones
  fallan en r o en el acuerdo. Las configuraciones usan h = 10; con h = 0 se
  corren todas las réplicas.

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
- **Réplicas.** Todos los nulos usan 1.000 réplicas, también el de PCD (la
  tesis usa 200), sin recorte en redes grandes. Con 200, las unidades con p
  cerca de 0,05 cambiaban de veredicto con la semilla: en Sampson, Cl1 pasaba
  de 3 a 1 de 4 periodos.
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

## Resultados (diciembre 2026)

Corridas `df4` y `df4-fields`, con 1.000 réplicas en todos los nulos y
parada temprana con h = 10. Medianas por unidad; "pasa" es la fracción de
unidades con q < 0,05 tras BH.

| Red | Nivel | Cl1 POL_e (null) | Cl2 Align (null) | Cl3 r / acuerdo (null) | Cl4 concordancia (null) |
|---|---|---|---|---|---|
| Senado EE.UU. | polarización estructural | 0,76 (0,31), 86 % | n/e | 0,88 (0,09) / 1,00 (0,99), 34 % | 0,91 (0,55), 79 % |
| Travian semanal | clivaje anclado | 0,86 (0,41), 4/4 | 0,84 (0,51), 2/2 | 0,87 (0,52) / 0,98 (0,77), 3/3 | 0,94 (0,88), 4/4 |
| Travian 30 días | polarización estructural, más Cl2 y Cl4 | 0,80 (0,37) | 0,84 (0,51) | n/e | 0,93 (0,91) |
| Clima ERSST, cuencas | clivaje débil | 0,98 (0,55), 5/5 | n/e | 0,86 (0,78) / 0,97 (0,91), 4/4 | 0,62 (0,57), 2/5 |
| Wikipedia RfA anual | polarización estructural | 0,72 (0,58), 10/10 | n/e | 0,24 (0,24) / 0,92 (0,93), 1/9 | n/e |
| CoW (Gallo) | polarización estructural | 0,92 (0,75), 13/13 | n/e | 0,99 (0,94) / 0,98 (0,94), 0/12 | n/e |
| Plantado temporal | clivaje débil | 0,52 (0,37) | n/e | 0,79 (0,14) / 0,85 (0,52), 19/19 | n/e |
| Sampson | sin polarización (p cerca de 0,05 en 2 de 4 periodos) | 0,64 (0,52), 1/4 | n/e | 1/3 | n/e |
| convote, senate-108, slovene, Nueva Guinea, plantado estático | polarización estructural | pasa | n/e | n/e | n/e |

Cl1 pasa en todas las redes, incluidas las de clima y Wikipedia. Por sí sola
no separa un clivaje de cualquier red con muchos negativos ordenados.

### El acuerdo de bloque se satura en redes con un signo dominante

En el Senado, el clima y CoW el null de permutación de signos da un acuerdo
de bloque entre 0,91 y 0,99. Cuando un signo domina, el vector propio líder
de la red permutada es casi del mismo signo en todos los nodos, y casi todos
"conservan su lado". Por eso el Senado falla Cl3 aunque r pase en el 89 %
de los congresos. La tesis no lo vio porque su red tenía un signo menos
dominante (null 0,56). Opciones: contrastar el acuerdo con el null que
conserva la magnitud y sortea el lado (el secundario de la tesis), o decidir
Cl3 solo con r. Pendiente de decisión; hasta entonces el veredicto de Cl3
del Senado no es concluyente.

### Travian: organizados contra no organizados

La bipartición de Travian no separa alianzas entre sí. En cada semana entre
80 y 84 % de los miembros de alguna alianza caen en un lado y entre 84 y
88 % de los jugadores sin alianza en el otro, y 92 a 93 % de las aristas
entre bloques son ataques. Unos dos tercios de las alianzas con al menos 5
miembros activos están del lado de los miembros y un tercio queda repartido
entre ambos bloques. Por eso el null de Cl4 es tan alto (0,84 a 0,91): la
concordancia se infla porque casi todos los miembros están de un lado.

La lectura sociológica es un clivaje "organizados contra atomizados", no
uno entre coaliciones. Para afirmarlo falta probar Cl4 con dos etiquetas por
separado: miembro contra no miembro, y alianza contra alianza solo entre
miembros.

### Clima

Las cuencas oceánicas anclan el eje en 2 de 5 ventanas (0,62 contra 0,57).
El eje persiste (r 0,86 contra 0,78), pero el null de r es alto: las
anomalías de temperatura cambian lento y cualquier eje de una ventana se
parece al de la siguiente. Queda en clivaje débil.

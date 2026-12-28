# Piloto 12 · Un eje histórico ante dos asuntos futuros de la ONU

**La evidencia más clara se concentra en desarrollo económico y derechos humanos.** Al retirar ambos temas de toda la historia, el mismo reparto de países anticipa sus coincidencias en 2010–2014 y 2015–2019 por encima del nulo de márgenes fijos. Solo en el segundo período supera además la regla de tasas en los dos asuntos. Los resultados dependen de las capas usadas para estimar el eje.

[Protocolo](../../paper/un-pilot.md) · [Cobertura](coverage.csv) · [60 exclusiones](pairs.csv) · [Resumen](summary.csv) · [Sensibilidades](sensitivity.csv) · [Pronóstico de la ventaja](reliability.csv)

## Qué se puso a prueba

Una partición de países se estima con cuatro temas en un quinquenio. El anterior permite medir memoria. Se excluyen los otros dos temas de ambos períodos de ajuste y se usa la misma partición para predecir si dos países votarán igual en cada tema excluido durante el quinquenio siguiente. El contraste cubre seis etiquetas ya estudiadas, con 15 exclusiones dobles en cada uno de cuatro cortes. No exige que los países carezcan de historia conjunta.

En las 1.115 decisiones elegibles de 1990–2019 se identifican 335 familias por coincidencia de títulos o descripciones normalizadas. Se excluye un acta sin título fiable. De las 205 primeras apariciones de 2000–2019, 164 tienen al menos tres votos del panel y ambos signos. Cada resolución evaluable reaparece en cinco exclusiones. Los paneles dependen de los cuatro temas usados para entrenar, aunque en estos datos coinciden los conjuntos de casos evaluables por tema y corte. Países, casos y quinquenios de entrenamiento se solapan.

**Cómo leer las tablas.** El acierto balanceado (BA) da igual peso al acuerdo y al desacuerdo en cada resolución. Cada decisión pesa igual dentro de su tema y cada tema pesa la mitad en el par. Los promedios se calculan sobre los pares que pueden evaluarse en ambos destinos. Las tasas se calculan en los cuatro temas de origen, igualando tamaños de los bandos y promediando 100 desempates. El eje anterior se estima un quinquenio antes que el eje de origen. Las comparaciones con ambos rivales son descriptivas.

| Prueba | Decisiones divididas / nuevas | Pares puntuables | BA eje | BA tasas | BA eje anterior | Gana a tasas en ambos | Nulo variable en ambos | Supera Holm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2000–2004 | 40/51 | 15/15 | 69,17 % | 63,29 % | 69,94 % | 13 | 1 | 0 |
| 2005–2009 | 66/81 | 15/15 | 67,69 % | 67,57 % | 68,91 % | 7 | 3 | 0 |
| 2010–2014 | 20/27 | 15/15 | 75,07 % | 73,71 % | 68,92 % | 13 | 1 | 1 |
| 2015–2019 | 38/46 | 10/15 | 74,28 % | 72,58 % | 74,64 % | 6 | 3 | 1 |

## G3 · Qué queda tras los controles

**Predicción.** El eje supera a las tasas en ambos destinos en 39 de 55 pares puntuables y al eje anterior en 23 de 55. La media de la menor ventaja sobre tasas es de solo **0,45 puntos porcentuales**. En cinco pares de 2015–2019 el único caso nuevo de colonialismo carece de contraste entre signos en el panel. No se puede medir BA en ese tema.

**Inferencia condicional.** En 47 de los 55 pares puntuables, al menos un destino no admite otra tabla con los mismos márgenes y ausencias. Quedan ocho pares con un estadístico variable en ambos destinos. En tres de esos ocho se gana a tasas en ambos asuntos. Para exigir evidencia en los dos se toma el mayor p unilateral y se ajusta Holm sobre los **60** pares previstos, con p = 1 en los indeterminados. Dos pasan. Solo uno de ellos gana también a tasas en ambos temas.

| Desarrollo económico y derechos humanos | Decisiones por tema | Exceso sobre el nulo en puntos | Ventaja sobre tasas en puntos | p conjunto ajustado |
|---|---:|---:|---:|---:|
| 2010–2014 | 5 y 9 | +16,88 y +6,12 | +1,18 y −0,68 | 0,015 |
| 2015–2019 | 15 y 8 | +2,87 y +7,16 | +2,93 y +2,60 | 0,015 |

Los p alcanzan el límite de resolución de 4.000 posiciones. En una [segunda ejecución posterior](long-run.csv), con otra semilla y 8.000 posiciones, pasan los mismos dos pares, con p ajustado de 0,0075. La variable aleatorizada es el voto dentro del destino, condicionada a márgenes. La prueba no atribuye significación al incremento sobre tasas. Estas dos ventanas proceden de la misma fuente y sus historias se solapan.

**Sensibilidad.** En el par de 2015–2019 la menor ventaja sigue positiva en los diez sorteos con volumen igualado y bajo el filtro adicional por título corto. Al retirar desarme del ajuste baja a −0,50 puntos. Los otros tres retiros conservan la dirección. Cambiar las entradas puede cambiar también el panel. Esta fragilidad impide atribuir un papel causal a desarme. Entre todos los pares puntuables, solo 20 de 55 mejoran sobre tasas tras cada uno de los cuatro retiros y 13 de 55 tras cada uno de los diez sorteos.

## Por qué 65 destinos quedan inmóviles

Esta comprobación se añadió **después** de ver los resultados. Se cuentan 120 evaluaciones de destino, dos por par. En cinco falta una decisión dividida. En 50 el estadístico varía y en las 65 restantes la tabla de votos es única bajo las restricciones del nulo. Aumentar el número de simulaciones en estos últimos casos no crea información.

**Criterio exacto.** Con la participación fija, orientar cada voto afirmativo desde la resolución al país y cada negativo desde el país a la resolución. Una tabla distinta con los mismos totales por país y resolución existe si y solo si este grafo bipartito contiene un ciclo dirigido.

- Invertir las aristas de un ciclo conserva en cada vértice un voto de cada signo entre las dos aristas modificadas y respeta las ausencias.
- Recíprocamente, si dos tablas compatibles difieren, las aristas cambiadas en la primera tienen tantas entradas como salidas en cada vértice. Ese subgrafo no vacío se descompone en ciclos dirigidos.

En la [implementación](../../../python/signed_roles/margins.py) se contrae cada paso resolución–país–resolución. Sea $C_{ij}$ el número de países que votan sí en $i$ y no en $j$. Una componente fuertemente conexa de dos o más resoluciones indica un ciclo. Hay $\sum_{i<j}C_{ij}C_{ji}$ intercambios elementales posibles en la tabla observada. Una máscara de ausencias puede permitir ciclos más largos aun cuando esa suma sea cero. Las [pruebas por enumeración](../../../tests/test_margin_support.py) incluyen ese caso. La existencia de otra tabla tampoco garantiza que cambie la BA ni que la trayectoria recorra todo el espacio. Aquí la unicidad explica exactamente las 65 trayectorias constantes con soporte.

## G4 · ¿Ayuda la memoria a anticipar la ventaja?

![Error de pronóstico de la menor ganancia en BA. La media histórica obtiene el menor error en los tres quinquenios.](reliability.svg)

**La media histórica gana en los tres cortes.** Al añadir memoria a la base de intensidad, actividad, cobertura y tamaño relativo, el error baja de 9,48 a 7,67 puntos en el primer corte, sube de 1,28 a 5,37 en el segundo y de 3,02 a 3,11 en el tercero. La regresión con concentración y memoria tampoco supera a la media. Con tres bloques temporales y pocos pares informativos, la ganancia incremental general queda indeterminada.

Esta regresión se ajusta a ganancias de pares de períodos ya concluidos. Usa todas las filas puntuables, independientemente de la movilidad del nulo. Puede haber observado esas etiquetas en períodos anteriores. La exclusión total de dos temas corresponde al eje de G3. La validación de G4 es temporal.

## Límites y siguiente decisión

- Las etiquetas proceden de [Voeten vía TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23). Ninguna familia normalizada cruza etiquetas. El filtro elimina repeticiones históricas de los destinos y no certifica novedad semántica. Los campos de enmienda y párrafo son desconocidos en todo el subconjunto.
- Las identidades se refieren a países observados. No se ha medido anclaje social independiente ni la formación de relaciones nuevas sin vecinos compartidos.
- Antes de reservar otra muestra, medir por tema cuántas tablas permiten variación bajo los márgenes y simular potencia con las máscaras reales. La prioridad es distinguir falta de información del nulo y ausencia de transferencia. El [registro](../../paper/claims.md) mantiene G4 abierta y acota la interpretación de G3.

## Reproducción

Desde la raíz, tras la [instalación](../../paper/repository.md), ejecutar la [configuración](../../../configs/experiments/un-cleavage.yaml) y, por separado, la segunda semilla.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/un-cleavage.yaml
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/un_cleavage.py results/un-long --seed 314159 --positions 8000
```

[Diseño inicial](https://github.com/bpalas/signed-networks-cleavages/commit/30120fb) · [Corrección de formato anterior al cálculo](https://github.com/bpalas/signed-networks-cleavages/commit/6d1d332) · [Estimación](../../../scripts/studies/un_cleavage.py) · [Variantes](../../../scripts/studies/un_controls.py) · [Regresión](../../../scripts/studies/un_reliability.py) · [Figura](../../../scripts/figures/un_reliability.py)

Los votos se descargan en caché local y se comprueban tres SHA-256. El ejecutor guarda el manifiesto en `results/un-cleavage/run.json`. La tabla `long-run.csv` conserva las columnas de identificación, valores p, estado, decisión y ganancia mínima de `results/un-long/pairs.csv` de la segunda semilla. En `pairs.csv` los prefijos `a_` y `b_` reflejan el orden de los temas, `gain` descuenta tasas y `excess` descuenta el nulo. `partition` distingue tanto el panel como su asignación de bandos. `switches` cuenta intercambios elementales y `unique_table` indica unicidad. Las celdas vacías señalan métricas que no se pudieron calcular.

En `sensitivity.csv`, `new` es el diseño principal, `all` admite todas las decisiones, `within` conserva una por familia en cada quinquenio, `original` conserva la regla de descripción sin corregir y `strict` exige también título corto conocido e inédito. `median` separa por la mediana de tasas sin igualar tamaños, `omit` retira una capa y `balanced` iguala volúmenes. Para cada variante, `positive` cuenta pares cuya menor ganancia media es positiva entre corridas válidas. Las dos últimas columnas usan los mismos pares en los dos diseños. El archivo local `sensitivity_runs.csv` permite inspeccionar cada retiro y sorteo.

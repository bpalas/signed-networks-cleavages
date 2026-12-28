# Piloto 11 · ¿Se repiten los bandos en dos asuntos futuros?

**Un solo eje anticipa coincidencias en ambas áreas excluidas.** Las tasas de pertenencia a la mayoría empatan con él en parte del primer período. La concentración y la memoria históricas no ordenan las ganancias como esperábamos. Es un ensayo de desarrollo en datos judiciales ya examinados.

[Diseño anterior al cálculo](../../paper/pilot.md) · [Resultados por exclusión](pairs.csv) · [Resumen](summary.csv) · [Sensibilidad](sensitivity.csv) · [Registro de hipótesis](../../paper/claims.md)

## Qué se pronostica

Para cada par de áreas excluidas, cuatro áreas del pasado determinan el panel de nueve jueces y un único reparto en bandos. Se predice si dos jueces quedarán del mismo lado de una decisión futura, sin ver votos de las dos áreas en ningún período de ajuste. Los jueces sí han coincidido en otros asuntos. Aquí no hay una prueba de parejas desconectadas.

El acierto balanceado (BA) promedia la proporción de acuerdos y la de desacuerdos correctamente clasificados dentro de cada caso. Después cada caso pesa igual dentro de su área y cada área pesa igual en el par. La tabla promedia los 15 pares por período. Solo se evalúan decisiones con mayoría y disidencia y al menos tres votos del panel. Cada área aparece en cinco pares. Los denominadores cuentan casos únicos en las seis áreas.

| Prueba | Casos evaluables | Eje de origen | Eje anterior | Tasas individuales | Media del nulo | Ambos superan el nulo¹ | Ambos mejoran sobre tasas² | Particiones distintas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2000–2004 | 193/356 | 66,49 % | 64,90 % | 60,62 % | 51,00 % | 15/15 | 6/15 | 1 |
| 2012–2014 | 95/187 | 66,75 % | 67,79 % | 50,36 % | 51,19 % | 15/15 | 15/15 | 2 |

1. La [trayectoria reversible](../../../scripts/margin_transfer.py) conserva quién votó, los totales por juez y el reparto por caso dentro de cada área de evaluación. Contrasta si queda estructura más allá de esos márgenes. Para exigir éxito en ambos destinos se toma el mayor valor p del par y se aplica Holm a los 30 pares. Los 30 alcanzan el límite de resolución de 1.000 posiciones, con p ajustado de 0,030. El nulo usa resultados observados para inferencia y no está disponible al pronosticar.
2. El rival ordena jueces por frecuencia histórica de pertenencia a la mayoría, asigna las tasas menores a un grupo del tamaño del bando con menor tasa media y promedia 100 desempates. El tamaño y la orientación dependen del eje. Se cuenta una mejora cuando la menor de las dos diferencias supera la tolerancia numérica. Esta comparación es descriptiva. La prueba contra el nulo no da significación a la ventaja sobre tasas.

![Menor ventaja de los dos destinos sobre la regla de frecuencias. En 2000–2004 hay nueve empates. En 2012–2014 hay mejora en los quince pares.](transfer.svg)

**Dos comprobaciones de fragilidad.** En un [análisis posterior](median.csv), asignar siempre los cuatro jueces de menor tasa a un grupo y los otros cinco al otro elimina la dependencia del rival respecto del eje. La BA de tasas pasa a 60,62 % y 50,85 %. Se mantienen las 6 y 15 mejoras dobles. La cobertura sigue siendo una limitación importante. En 2011 solo dos decisiones divididas sostienen el eje de la Primera Enmienda cuando entra en el ajuste. En 2012–2014 solo cuatro permiten evaluar federalismo.

## Qué cambia para el artículo

- **G3, transferencia.** Los resultados justifican una réplica. Los 30 contrastes comparten casos, paneles y modelos. Al contar las particiones después del análisis, ignorando la orientación, aparecen una y dos respectivamente. La actualización del eje tampoco gana siempre al eje anterior.
- **G4, valor adicional de la memoria.** La correlación de rangos entre concentración por memoria y la menor ventaja sobre tasas es −0,14 y −0,59. Son descripciones de dos orígenes. No permiten inferir un efecto negativo general ni ajustar y comprobar una regla de fiabilidad. El siguiente paso es [probar el incremento en otros orígenes de la ONU](../../paper/claims.md).
- **Alcance social.** La mayoría judicial se define dentro del caso. No equivale a una posición ideológica fija. Para hablar de clivaje aún se necesita evaluar antagonismo, estabilidad frente al ruido y anclaje independiente. No se ha controlado por partido ni se ha medido identidad social.

## Reproducir desde la raíz

Tras la [instalación](../../paper/repository.md), el primer comando descarga los votos públicos de [SCDB 2015](https://github.com/mjbommar/scotus-predict-v2/tree/e34e372efb6e20a3d35799ac4013540ee00d5380/data/input) si faltan, comprueba el SHA-256, agrupa expedientes consolidados y escribe las tablas, figura y manifiesto. La segunda ejecución es una sensibilidad posterior al primer resultado. Cambia semilla, desempates y longitud de trayectoria. Mantiene los recuentos de éxito y lleva el p ajustado a 0,0075. Comparte los mismos datos. La tercera cambia únicamente el criterio de separación por tasas.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/cleavage_pilot.py results/cleavage-pilot-sensitivity --positions 4000 --seed 314159
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/cleavage_pilot.py results/cleavage-pilot-median --positions 1000 --seed 271828 --median-rates
```

[Diseño inicial en Git](https://github.com/bpalas/signed-networks-cleavages/commit/3bb945e) · [Implementación](../../../scripts/studies/cleavage_pilot.py) · [Configuración](../../../configs/experiments/cleavage-pilot.yaml) · [Figura](../../../scripts/figures/cleavage_transfer.py)

En `pairs.csv`, los prefijos `a_` y `b_` corresponden a `first` y `second`. `gain` resta la BA de tasas y `excess` resta la media de la trayectoria. `partition` es un identificador local al origen. `status` permite conservar exclusiones fallidas. Los valores se publican con ocho decimales.

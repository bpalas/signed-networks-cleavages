# B3 · ¿Cuánto cambio aparece con bandos fijos?

**Decisión.** Mantener la transferencia a parejas ausentes como resultado
exploratorio. Un cambio de bando estimado puede deberse a ruido y cobertura.
Para interpretar un realineamiento hacen falta controles que reproduzcan el
muestreo chileno. Este experimento no activa la calibración confirmatoria de
[B2](https://github.com/bpalas/signed-networks-cleavages/pull/37).

## Auditoría del piloto por titulares

En [la PR 12](https://github.com/bpalas/signed-networks-cleavages/pull/12)
el ajuste de 2014–2017 pronostica 2018–2021 y el de 2018–2021 pronostica
2022–2025. Cada fila cuenta parejas del tema ausentes del entrenamiento
anterior. Las columnas + y − cuentan las evaluables según el signo observado.
La cobertura conjunta divide su suma por todas las ausentes del tema.

| Destino | Tema | + | − | Disponibles | Cobertura | BA anterior | BA frecuencia |
|---|---|---:|---:|---:|---:|---:|---:|
| 2018–2021 | Previsión | 325 | 345 | 1.181 | 56,7 % | 63,2 % | 57,7 % |
| 2018–2021 | Seguridad | 128 | 198 | 501 | 65,1 % | 73,0 % | 50,8 % |
| 2022–2025 | Previsión | 260 | 257 | 771 | 67,1 % | 65,0 % | 55,6 % |
| 2022–2025 | Seguridad | 214 | 211 | 641 | 66,3 % | 74,1 % | 50,1 % |

[Ocho filas con las parejas repetidas](axis-pairs.csv). El archivo distingue
signos entre las evaluables y carece del desglose de las excluidas por signo.
La ventaja observada frente a la frecuencia individual va de 5,5 a 24,0
puntos de acierto balanceado (BA). Las p publicadas contrastan el eje con
permutaciones, por lo que no demuestran superioridad frente a la frecuencia.

El pronóstico usa exclusivamente el panel anterior. La
[comparación temporal](axis-empirical.csv) exige actores con bando en ambas
ventanas e incluye parejas repetidas. En ese segundo panel el cambio aparente
es 16,51 % y 17,03 %. La ventaja simétrica G va de 6,05 a 9,80 puntos.
No mezclar los denominadores de estos dos análisis.

## Simulación pareada

Usamos 160 actores en dos bandos de 80, fijos en ambas ventanas. Para cada
semilla de 271828 a 273827 se sortean parejas sin reemplazo dentro de cada
ventana y de forma independiente entre ventanas. Se reservan B y C con 600 y
300 parejas, disjuntas del ajuste y entre sí, con 15 % de errores de signo.
La ventana inicial tiene 1.200 parejas de ajuste y error de 15 %. En la
siguiente varían la cobertura y el ruido. Las cuatro variantes comparten
actores, parejas reservadas y sorteos de ruido. La muestra de 600 para ajuste
es un subconjunto de la de 1.200. Las 8.000 combinaciones usan 2.000 semillas
independientes.

Reestimamos con [chile_v5.fit](../../scripts/chile_v5.py), grado mínimo cinco,
y comparamos sobre actores comunes. El cambio aparente es 100 × (1 − A)
tras alinear etiquetas. La ventaja hacia adelante mide BA del eje local menos
BA del anterior sobre el destino. La inversa intercambia las ventanas. G
promedia ambas ventajas según la [definición del piloto](axis-continuity.md).
El percentil 95 resume la distribución simulada de cada métrica.

| Parejas de ajuste finales | Error final | Cambio medio | Cambio p95 | G p95 en B | G p95 en C |
|---:|---:|---:|---:|---:|---:|
| 1.200 | 15 % | 0,50 % | 1,26 % | 0,49 | 0,65 |
| 600 | 15 % | 2,93 % | 5,80 % | 1,30 | 1,64 |
| 1.200 | 30 % | 11,05 % | 18,13 % | 1,76 | 2,68 |
| 600 | 30 % | 30,09 % | 46,38 % | 2,95 | 4,26 |

[Resultados agregados](b3-stable.csv), con 2.000 réplicas válidas por celda.
Al leer en sentido inverso el escenario de 1.200 parejas y 30 % de error,
la calidad del ajuste mejora del 30 % al 15 % de error. Actualizar aumenta
el acierto medio en 13,02 puntos en B y 13,05 en C sin cambio político.
G medio es −0,11 puntos en ambos temas. Las ventajas en direcciones opuestas
se compensan en este diseño. Conviene publicar las dos junto con G.

Los errores independientes y las parejas uniformes omiten concentración por
actor, artículos compartidos, recambio y dependencia entre temas. Estos
percentiles no proporcionan valores p para Chile. El control siguiente es
partir artículos por fuente y fecha dentro de cada ventana y contrastar esa
variación con la temporal a cobertura comparable.

## Reproducción y comprobaciones pendientes

Las [pruebas](../../tests/test_b3_stable.py) verifican el resumen publicado,
la invariancia del pronóstico ante cambios en el entrenamiento futuro,
parejas invertidas y empates anteriores en datos sintéticos. El
[control de artículos](../../scripts/axis_continuity.py) detiene el piloto
por titulares si un identificador cruza capas o ventanas antes de agregar.
Este control es específico de la clasificación exclusiva por titular.

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.b3_stable > results/b3-stable.csv
.venv/bin/python -m pytest tests/test_axis_continuity.py tests/test_b3_stable.py
```

La revisión privada de Chile v5 indicada en [la nota](chile-v5.md) no estaba
disponible. Para verificar la separación de artículos y reproducir las ocho
filas cuando estén presentes los dos Parquet verificados, ejecutar desde la raíz

```bash
.venv/bin/python -m scripts.axis_continuity pairs > results/b3-pairs.csv
diff -u docs/research/axis-pairs.csv results/b3-pairs.csv
```

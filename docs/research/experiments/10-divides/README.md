# 10 · Cuando cambia la polarización, ¿cambian también los bandos?

> **Resultado, exploratorio.** En el Senado de EE. UU. (1789–1989), poco. La intensidad cambia con seguridad en 25
> de 99 pasos entre congresos. En ellos queda el 90 % de la división (87 a 93), igual que en los demás (87 %).
>
> **En el foro de DerStandard la respuesta sigue abierta.** Solo hay 8 cambios así en 40 pasos, y queda el 84 % (80
> a 92). La pérdida se concentra en dos años, 2015-16 y 2021-22.
>
> **Los bandos se pierden donde la división es débil, y con los años.** En el tercio de pasos que empieza con
> menos intensidad queda el 79 % en el Senado y el 82 % en el foro. En el tercio que empieza con más, el 95 % y
> el 91 %. Y entre los mismos senadores queda el 93 % a los 2 años y el 82 % a los 8.

Es la primera prueba de la pregunta central adoptada el 26 de diciembre de 2026. Pregunta y reglas se
eligieron con datos ya abiertos. La confirmación está escrita en el [protocolo](protocol.md) y no se ha
ejecutado.

## La matriz

| | Los bandos siguen | Los bandos cambian |
|---|---|---|
| **La intensidad sigue igual** | Persistencia | Realineamiento |
| **La intensidad cambia** | Activación o debilitamiento | Transformación conjunta |

- **Intensidad.** Cuántos puntos más de acuerdo hay dentro de un bando que entre bandos. Un valor de 0,30 son
  30 puntos.
- **Bandos.** Qué parte de la división de una fecha explican los bandos de la otra. No es un porcentaje de
  personas. También baja si cambia el peso de dos divisiones fijas, sin que nadie cambie de lado
  ([por qué](../../structural-memory/README.md#2-qué-miden-los-triángulos-y-qué-no-identifican)).
- **Vaivén de los asuntos.** La intensidad también se mueve porque se votan otras cosas. Se mide entre la
  primera y la segunda mitad de un mismo período, y se suma al error de cada cambio entre fechas.
- **Cambio seguro.** El intervalo del 90 %, con error y vaivén, no incluye «igual».
- **Casilla segura.** Es más exigente. «Sigue igual» pide que todo el intervalo quede entre 0,80 y 1,25 veces la
  intensidad anterior, y que quede al menos el 80 % de la división. «Cambia» pide que quede todo fuera.

![Cada cambio en la matriz](matrix.png)

## Cómo se mide

Se comparan siempre las mismas personas en las dos fechas. Se quita el acuerdo medio y la tendencia de cada
una. Después se miran tríos de personas, con cada lado del trío en artículos distintos. Así el ruido no suma
intensidad ni hace parecer distintas dos divisiones iguales.

El error sale de repetir la cuenta 20 veces, cada una sin un tramo seguido de días o artículos y sin una
parte de las personas. Las votaciones de un mismo día van juntas.

**Comprobaciones**

- **Donde nada cambia.** Cada período se parte en dos mitades de tramos alternados. Hay 2 falsos cambios de
  intensidad en 88 comparaciones del Senado y 1 en 45 del foro. Queda el 101 % y el 100 % de la división. En
  [MovieLens](map-movielens.csv), con las películas repartidas al azar en cinco partes, hay 1 en 4.
- **Donde solo cambian los asuntos.** La intensidad cambia en el caso típico ×1,18 entre las dos mitades de un
  congreso, y ×1,12 entre las de un año del foro. Descontado ese vaivén, las mitades dan un 9 % y un 7 % de
  falsos cambios. Sin descontarlo serían un 23 % y un 33 %.
- **Verdad conocida.** Las [pruebas](../../../../tests/test_divides.py) simulan una división cuya intensidad
  baja un tercio mientras una de cada diez personas cambia de lado. El medidor recupera las dos cosas.
- **Revisión.** Cuatro agentes revisaron por separado el programa, el protocolo, las figuras y el texto. De ahí
  sale el descuento del vaivén: antes había 33 cambios seguros en el Senado y 14 en el foro.

## 1 · Cuando cambia la intensidad

| Cambios entre períodos seguidos | Pasos | Cambio seguro de intensidad | Queda de la división en ellos | En los demás |
|---|---:|---:|---:|---:|
| Senado de EE. UU., cada 2 años | 99 | 25 | 90 % (87 a 93) | 87 % |
| DerStandard, cada año, 5 temas | 40 | 8 | 84 % (80 a 92) | 89 % |

- **Senado.** En 17 de los 25 pasos los bandos siguen con seguridad, en 8 no se sabe y en ninguno cambian con
  seguridad.
- **Foro.** Siguen en 2, no se sabe en 5 y cambian en 1 (economía, 2014-15 a 2015-16). Son pocos casos.
- **Los saltos grandes sí cuestan algo.** En el tercio de pasos con el salto más grande queda el 81 % en el
  Senado y el 86 % en el foro. En el tercio con el más pequeño, el 93 % y el 91 %. Muchos de esos saltos empiezan o
  terminan en una división débil. A igual debilidad la relación sigue siendo negativa, pero no es segura: −0,16
  (de −0,37 a 0,04) y −0,32 (de −0,59 a 0,13).
- **Los cambios seguros se concentran en una época.** 17 de los 25 empiezan entre 1867 y 1931, y uno solo
  después ([por épocas](eras-senate.csv)).

## 2 · Dónde se pierden los bandos

![Lo que queda según la intensidad y según los años](losses.png)

**Donde la división es débil**

| Intensidad al empezar | Senado | Queda | Foro | Queda |
|---|---:|---:|---:|---:|
| Tercio menor | 21 puntos | 79 % | 10 puntos | 82 % |
| Tercio medio | 32 puntos | 89 % | 20 puntos | 90 % |
| Tercio mayor | 48 puntos | 95 % | 32 puntos | 91 % |

La correlación de rangos es 0,53 (0,29 a 0,69) en el Senado y 0,58 (0,26 a 0,79) en el foro. No es ruido: donde
nada cambia no aparece (−0,25 y −0,01). Pero tiene tres límites:

- En el Senado casi no se ve desde 1933 (0,13 en 27 pasos).
- Dentro de cada tema del foro es menor y no es segura (0,35; de −0,05 a 0,65).
- En el foro aparece también entre las dos mitades de un mismo año (0,55). Puede venir de que se discuten otros
  asuntos, no de que la gente cambie de lado.

**Con los años, aunque la intensidad sea parecida**

| Distancia, mismos senadores | Todos los pares de fechas | Pares con intensidad parecida |
|---|---:|---:|
| 2 años | 93 % | 93 % |
| 4 años | 89 % | 90 % |
| 8 años | 82 % | 85 % |

Entre los 2 y los 8 años se pierden 11 puntos más (8 a 16). Con intensidad parecida, entre 0,80 y 1,25 veces,
son 8 (4 a 13). En el foro, en promedio de cinco temas, queda el 88 % a un año, el 63 % a los cuatro y el 50 % a
los seis. A esa distancia va del 60 % en política interna al 35 % en web. Es una sola historia de nueve años, así
que el foro no lleva intervalo.

## 3 · Un caso por casilla

| Casilla | Caso | Intensidad | Queda de la división |
|---|---|---:|---:|
| Persistencia | DerStandard, política interna, 2017-18 a 2018-19 | ×1,00 (0,87 a 1,15) | 97 % (96 a 98) |
| Activación | Senado, 1895 a 1897 | ×1,90 (1,46 a 2,49) | 92 % (85 a 99) |
| Debilitamiento | Senado, 1889 a 1891 | ×0,54 (0,39 a 0,74) | 97 % (90 a 103) |
| Realineamiento | DerStandard, política internacional, 2014-15 a 2016-17 | ×0,99 (0,83 a 1,18) | 67 % (59 a 76) |
| Transformación conjunta | DerStandard, política interna, 2013-14 a 2015-16 | ×1,69 (1,42 a 2,01) | 70 % (65 a 74) |

El realineamiento es el caso que un índice de polarización no ve. En 2016-17 el foro se divide sobre política
internacional tanto como dos años antes, pero un tercio de la división es otra. Es el único seguro en 180 pares
de años.

**Un cambio suelto casi nunca se puede clasificar.** Quedan sin casilla segura 95 de los 99 pasos del Senado y 35
de los 40 del foro. La respuesta sale del conjunto.

## 4 · Política interna del foro, año por año

| | 13-14 | 14-15 | 15-16 | 16-17 | 17-18 | 18-19 | 19-20 | 20-21 | 21-22 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Intensidad, en puntos | 22 | 24 | 37 | 33 | 34 | 34 | 27 | 25 | 19 |
| Queda de la división del año anterior | | 91 % | 86 % | 95 % | 95 % | 97 % | 96 % | 94 % | 85 % |
| Queda de la división de 2013-14 | | 91 % | 70 % | 68 % | 66 % | 62 % | 63 % | 58 % | 48 % |
| Comparte con la división internacional | 30 % | 47 % | 80 % | 79 % | 85 % | 89 % | 87 % | 90 % | 56 % |

La última fila mide si la misma división ordena dos temas. Sube cuando la intensidad salta en 2015-16, pero
sigue alta mientras la intensidad baja, hasta 2021-22.

**En el foro la pérdida no es pareja.** En promedio de los cinco temas, de un año al siguiente queda 86, 80, 92, 90,
96, 92, 89 y 78 %. Los dos años con más pérdida son 2015-16 y 2021-22. El segundo coincide con el quiebre de fines
de 2021 que ya describe [otra nota](../../derstandard-persistence.md).

## Qué no dice esta nota

- **No es una confirmación.** Pregunta, reglas y casos se eligieron viendo estos datos.
- **La agenda no está del todo descontada.** Si un congreso entero se dedica a otro asunto, eso todavía cuenta
  como cambio de intensidad. Y la pérdida de bandos con los años también puede venir de que cambian los asuntos.
- **Solo cuenta a quienes siguen.** El recambio de personas queda fuera.
- **Los primeros congresos son pequeños.** En los pasos que empiezan en 1791, 1821, 1823 y 1849 los bandos cambian
  con seguridad, pero no se sabe si cambió la intensidad. Por eso no están entre los 25.
- **En el foro pesan mucho los comentarios con cientos de votos**, y solo hay personas muy activas.
- **Los demás sistemas no responden.** La [ONU](map-un.csv) vota en 26 a 43 días cada cinco años, y solo se pueden
  medir 5 cambios. En el [Parlamento Europeo](map-ep.csv) (17 medidos), la [prensa chilena](map-chile.csv) (25) y
  [Birdwatch](map-birdwatch.csv) (2) ninguno es seguro. En los tres falta descontar el vaivén, y en Chile los
  temas no están validados ni los artículos ordenados por fecha.
- **Para el Congreso no es un hallazgo nuevo.** Poole y Rosenthal ya concluyen que el gran cambio en la
  estructura del voto ocurre a comienzos de la década de 1850, y que los realineamientos de 1890 y 1930
  siguieron la misma línea ([resumen del capítulo](https://www.taylorfrancis.com/chapters/mono/10.4324/9780203789223-5/party-realignment-congress-keith-poole-howard-rosenthal)).
  [Mucha et al. (2010)](https://arxiv.org/abs/0911.1824) siguen a los grupos del Senado en el tiempo, y
  [Waugh et al. (2011)](https://arxiv.org/abs/0907.3509) relacionan polarización y cambios de mayoría. Aquí el
  Congreso sirve para probar el medidor. Lo que se agrega es medir las dos cosas con la misma regla y su
  error, también donde no hay partidos.

## Para repetirlo

```bash
.venv/bin/python -m scripts.divides download    # Senado, congresos 1 a 100, desde Voteview
.venv/bin/python -m scripts.divides map         # unos 3 minutos
.venv/bin/python -m scripts.divides years       # DerStandard, unos 5 minutos
.venv/bin/python -m scripts.divides distances
.venv/bin/python -m scripts.divides summary
.venv/bin/python -m scripts.plot_divides
```

Tablas: [cambios del Senado](map-senate.csv), [del foro](map-derstandard.csv), [por tercios](thirds.csv), [por
distancia](distances.csv) y [resumen](summary.csv). El código es [divides.py](../../../../scripts/divides.py).
Los votos individuales del foro y los datos de Chile no se publican, solo sus agregados.

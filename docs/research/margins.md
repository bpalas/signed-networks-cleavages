# E5 · ¿Hay coaliciones que las propensiones individuales no explican?

## Protocolo previo a la comparación

Partimos del [contraste de transferencia](un-transfer.md). La unidad es un
tema en un quinquenio. Fijamos el estimador de proyectores con igual peso
desde los otros cinco temas y el acierto balanceado por votación dividida.
Comparamos dos predicciones sobre los mismos pares. La contemporánea usa
los cinco temas del período evaluado. La rezagada usa únicamente sus votos
del quinquenio anterior, con el mismo panel de actores evaluables.

- ONU, quinquenios de 1995 a 2019 con las reglas de elegibilidad del piloto.
  Si faltan decisiones divididas, informar el caso sin puntuar.
- Corte Suprema de EE. UU., los seis temas y nueve jueces del piloto.
  Usar 1995–1999 y 2000–2004 para la transferencia contemporánea.
  Evaluar transferencia desde el pasado en la segunda ventana.
- Nulo condicional uniforme en matrices de votos con los mismos totales por
  actor y decisión dentro del tema, manteniendo fija la máscara de ausencia.
  Usar una trayectoria reversible de 4.000 posiciones con el dato en un índice
  uniforme. Contraste superior con empates incluidos. Aplicar Holm al 5 %
  sobre todos los temas y ventanas de cada fuente y tipo de predicción.
  Registrar si el estadístico no varía. Evitar interpretar falta de variación
  como evidencia de ausencia de estructura.
- Describir por separado las votaciones con al menos un tercio de votantes
  válidos en cada lado, y las que tienen menos. Registrar también el tamaño
  del grupo estimado. Este corte facilita comparar fuentes de distinto tamaño.
- Simular bandos de 1, 5, 10, 20, 33 y 50 actores entre 100, con la misma
  probabilidad de error en cada voto. Separar orientación constante de la
  propuesta y orientación variable. Contrastar la predicción desde otros temas
  y la frecuencia individual de sí. La orientación se refiere al bando que
  vota sí en una resolución, sin cambiar la identidad de los grupos.

El análisis es exploratorio. Los períodos de ambas fuentes ya se han usado
en otros pilotos. No se seleccionarán ventanas ni pesos por significancia.

### Réplica adicional definida tras el primer análisis

El primer contraste mostró transferencia condicional en los seis temas
judiciales. Para comprobar su alcance con una composición distinta reservamos
los términos 2012–2014, tras verificar que los nueve identificadores de jueces
se mantienen desde 2010. Usaremos 2010–2011 para estimar los mismos cinco
temas de entrada por ronda. Evaluaremos el sexto solo en 2012–2014, con el
mismo nulo, corrección de Holm sobre seis y sin seleccionar por rendimiento.
Si una capa de entrenamiento carece de eje, se informará la limitación.
Además mediremos la concordancia de bandos entre ventanas consecutivas
del análisis inicial, sobre los mismos actores y permitiendo invertir etiquetas.

## Resultados para C1 y C2

**La transferencia puede persistir aunque cambien los integrantes de los
bandos.** En la ONU el resultado más constante se concentra en un tema.
En la Corte Suprema de EE. UU. aparece en los seis temas y resiste una
evaluación en otro período con otra composición. Los dos sistemas tienen
tamaños, agendas y reglas de voto distintos. La comparación es descriptiva.

![Exceso de acierto por tema y ventana](margins.png)

### C1 · ¿Qué queda al conservar la propensión de cada actor?

| Fuente y evaluación | Votaciones divididas | Acierto | Referencia | Diferencia en puntos | Contrastes positivos tras Holm |
|---|---:|---:|---:|---:|---:|
| ONU, mismo período, 1995–2019 | 783 | 71,0 % | 69,3 % | +1,7 | 7/30 |
| Corte, mismo período, 1995–2004 | 415 | 65,4 % | 52,2 % | +13,2 | 12/12 |
| Corte, desde 2010–2011 hacia 2012–2014 | 95 | 67,8 % | 50,5 % | +17,3 | 6/6 |

Medias simples de los aciertos de cada tema y ventana. El nulo utiliza los
totales de la evaluación como restricciones del contraste y no como predictores.
No atribuimos significancia al promedio global. Las rondas comparten datos.

En la ONU en 1995–1999 el mismo 72,6 % de acierto se compara ahora con
71,2 % de referencia frente al 61,1 % del control estratificado anterior.
Solo derechos humanos supera el nuevo control ese quinquenio. En todo el
período supera el control en cinco de cinco ventanas, con ventaja media de
12,1 puntos. Desarrollo económico lo supera en 2010–2014 y 2015–2019.
Los siete contrastes tienen p ajustado de 0,0075. En nueve de treinta
comparaciones contemporáneas el acierto de la trayectoria nula no varió
a la precisión publicada. Esos casos son poco informativos.

De 951 resoluciones elegibles de la ONU, 783 son evaluables. Solo 24 de ellas
tienen al menos un tercio de los votos en cada lado. En la Corte 244 de 415
fallos divididos cumplen esa condición. En la réplica de 2012–2014 se evalúan
95 de 187 casos. El acierto por fallo promedia 72,2 % en los 66 con ambos
lados amplios y 52,2 % en los otros 29. Esta diferencia no estima un efecto
causal del tamaño. La composición de temas también puede cambiar.

### C2 · Dos sentidos distintos de persistencia

En la ONU, usar solo los otros cinco temas del quinquenio anterior da las
mismas siete celdas positivas tras Holm. El panel se restringe por disponibilidad
en ambos períodos. Es una prueba retrospectiva condicionada a esa cobertura.
En particular, al excluir derechos humanos, la correlación absoluta de las
etiquetas binarias obtenidas de los otros temas en ventanas sucesivas fue
0,31, 0,27, 0,90 y 0,93 sobre 136, 149, 163 y 173 países comunes.
La transferencia hacia derechos humanos fue repetible incluso en las primeras
transiciones con poca estabilidad de bandos. El número de actores del grupo
menor estimado pasó por 34, 4, 50, 46 y 49. No inferimos una realineación
política sin comprobar la sensibilidad a cobertura y composición.

En la Corte de 1995–2004, cada una de las seis exclusiones recuperó la misma
partición entre quinquenios, salvo invertir los nombres de los grupos.
El eje del pasado supera el control en las seis áreas del quinquenio siguiente.

**Réplica en otra composición.** En 2010–2011 las seis exclusiones produjeron
una sola división de cuatro y cinco jueces. En 2012–2014 los seis p ajustados
fueron 0,0015. Federalismo tiene solo cuatro fallos evaluables. Como comprobación
exploratoria posterior enumeramos las 126 divisiones de cuatro frente a cinco.
Una sola alcanzó el máximo del acierto medio sobre temas en 2012–2014 y fue
la estimada con los años anteriores. Esta comparación mantiene intactos todos
los fallos. El rango es descriptivo, sin asumir 126 pruebas independientes.
La réplica no implica que sean los mismos bandos de 1995–2004.

### Qué mide el control

En cada tema reservado los registros binarios son sí/no o mayoría/disidencia.
Se mantienen fijos los pronósticos. Dos columnas elegidas al azar intercambian
votos entre los actores que votaron opciones opuestas en ambas. Permutamos
uniformemente la primera opción dentro de esos actores y asignamos la opuesta
en la segunda columna. Se conservan la máscara y las sumas por fila y columna.
Se opera sobre decisiones evaluables dentro del panel. La referencia permite
coaliciones distintas con las mismas frecuencias individuales.

La transición es reversible para el nulo uniforme porque el conjunto de
actores intercambiables y el número de sí dentro de él se conservan en ambos
sentidos. Situamos la matriz observada en una posición uniforme entre 4.000.
Simulamos hacia ambos extremos, con tantos intercambios propuestos por paso
como decisiones evaluables. Bajo el nulo, por reversibilidad, la posición
observada es uniforme condicionada a la trayectoria. El p es la fracción de
posiciones con acierto igual o superior, incluida la observada. Los empates
son conservadores. Las posiciones están correlacionadas. El promedio de una
trayectoria puede ser sensible a mezcla lenta y a componentes desconectados.
No se preservan dependencias entre expedientes ni familias de resoluciones.
El control de Holm se aplica dentro de cada fuente y tipo de predicción,
con la réplica adicional en una familia aparte.

### Simulación · Por qué ayuda observar pares

En 1.200 paneles de 100 actores, seis temas y 30 decisiones por tema se invierte
cada voto con probabilidad 0,10. El antagonismo entre pares se mantiene en
expectativa. Invertir una columna completa conserva exactamente cada relación
entre pares. Comparamos propuestas siempre orientadas al mismo bando con
propuestas que alternan orientación. El predictor por frecuencia de sí recibe
incluso el tamaño real de la minoría. Se usan las mismas semillas en ambos casos.

| Minoría real | Acierto de red en ambas orientaciones | Frecuencia de sí, fija | Frecuencia de sí, alternada |
|---|---:|---:|---:|
| 1 % | 51,1 % | 54,3 % | 50,0 % |
| 5 % | 63,9 % | 65,8 % | 49,9 % |
| 10 % | 73,3 % | 73,3 % | 49,9 % |
| 20 % | 79,8 % | 79,8 % | 50,0 % |
| 33 % | 81,9 % | 81,9 % | 50,0 % |
| 50 % | 82,1 % | 82,1 % | 50,1 % |

Con orientación fija, la pertenencia a grupos puede quedar codificada en
los propios márgenes. Por eso no superar el control condicional tampoco
descarta un eje real. Con minoría de 1 %, incluso conocer los bandos da
solo 54,3 % de acierto balanceado en las votaciones ruidosas. Cambia también
la dificultad de la métrica. El tamaño de la minoría de una votación y el
del grupo estimado son cantidades distintas.

## Reproducción

Desde la raíz con el proyecto instalado. La figura requiere Matplotlib.

```bash
export OPENBLAS_NUM_THREADS=1
python -m scripts.margin_transfer > docs/research/margins.csv
python -m scripts.minority_control > docs/research/minority.csv
python -m scripts.coalition_check > docs/research/judicial-holdout.csv
python -m scripts.coalition_check --transitions > docs/research/continuity.csv
python -m scripts.plot_margins
```

[Contrastes](margins.csv) · [Simulación](minority.csv) ·
[Réplica judicial](judicial-holdout.csv) · [Transiciones](continuity.csv) ·
[Datos y paneles](vote-replication.md)

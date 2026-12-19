# Redes de discusión de Fraxanet y colaboradores

## Alcance y plan de la prueba

Usamos dos tipos de evidencia. Las figuras de la autora contienen resúmenes
de DerStandard por etiqueta y de Birdwatch por ventana. La segunda parte
usa un archivo público de Birdwatch conservado por Katya Simpson. Es una
reconstrucción independiente de la plataforma en fechas solapadas con BW1.
No disponemos del archivo original de aristas y particiones de OSF ni del
corpus de hilos de DerStandard. No combinamos identificadores entre fuentes.

**Prueba exploratoria fijada antes de calcular aciertos.** Se examinó la
cobertura. Usar todas las evaluaciones de versión 1 con acuerdo o desacuerdo
explícito en enero–junio de 2021. La utilidad de una nota es otra variable.
Conservar la última evaluación por persona y nota. Cada nota se clasifica
por el motivo que registró el autor. Usar error factual, contexto faltante,
afirmación sin verificar, motivos múltiples y contenido no engañoso. Excluir
tuits con notas de clases distintas antes de separar las capas. Son tipos de
verificación, no etiquetas temáticas de contenido.

Reservar cada clase completa y predecir coincidencia entre evaluadores en
la misma nota a partir de las otras cuatro. Repetir con entrenamiento anterior
al 1 de abril y prueba desde esa fecha, excluyendo los tuits que atraviesan
el corte. Requerir al menos cinco votos de entrenamiento en dos o más clases,
y puntuar entre actores con pronóstico. Estimar mediante el consenso de
proyectores del estudio anterior. Medir acierto balanceado por nota dividida
con al menos tres votantes y promediar por nota. Publicar cobertura.
Comparar con el nulo de márgenes fijos por evaluador y nota, usando la prueba
reversible de 4.000 posiciones y Holm sobre cinco exclusiones por diseño.
Informar también un control menos restrictivo que permuta identidades dentro
de estratos de actividad y frecuencia de acuerdo en entrenamiento. En matrices
dispersas el nulo de márgenes puede no mover el estadístico.

## ¿Más votos negativos implican mayor alineación?

![Alineación en DerStandard y transferencia en Birdwatch](fraxanet.png)

En DerStandard, «America» y «coronavirus» tienen cerca de 1,75 millones
de votos cada uno. El porcentaje negativo es casi idéntico (18,23 % y
18,00 %), pero la alineación SAIr publicada alcanza 0,272 y 0,124.
El par ilustra una diferencia observada al explorar los datos.

En las [figuras de Fraxanet](https://emmafrax.github.io/scatter.html)
y [su segunda versión](https://emmafrax.github.io/scatter_dc.html)
comparamos las trazas de puntos, dando igual peso a cada etiqueta.
La correlación de rangos entre negatividad y SAIr cambia según el nivel.

| Nivel | Etiquetas | Spearman | Parcial por volumen | Coincidencia entre cuartiles superiores |
|---|---:|---:|---:|---:|
| General | 19 | 0,007 | 0,035 | 2/5 |
| Tema | 79 | 0,239 | 0,159 | 8/20 |
| Subtema | 121 | −0,004 | −0,017 | 11/31 |

Los [resúmenes](fraxanet-levels.csv) son descriptivos. Las etiquetas
pueden compartir votos. Tampoco podemos identificar bandos a partir de
las 32 ventanas solapadas de [BW1](https://emmafrax.github.io/BW1.html),
donde SAIr fluctúa entre 0,544 y 0,758. SAIr pertenece al
[estudio original](https://doi.org/10.1093/pnasnexus/pgae276).
El panel derecho mide otra cantidad.

## C1 · ¿Se transfiere la división entre motivos de verificación?

El [archivo de Birdwatch](https://github.com/katyasmpsn/thesis/tree/2c7e8d2468552cf5f8ab1906c6f369d8e5323566/data)
aporta 32.650 evaluaciones explícitas de 2.551 personas sobre 5.628 notas.
Tras separar los tuits y seleccionar las cinco clases quedan 12.748 votos
en 3.187 notas. Podemos evaluar 572 notas con 2.755 votos. La cobertura
limita la conclusión a notas con desacuerdo y evaluadores recurrentes.

Para cada par de evaluadores predecimos votos iguales si el modelo los
ubica en el mismo bando. En cada nota promediamos la proporción de aciertos
en pares coincidentes y en pares discrepantes. Cada nota pesa igual.
El [control de márgenes fijos](margins.md) mantiene quién evaluó qué,
el total de acuerdos de cada persona y el de cada nota. La tabla muestra
la media del recorrido de control y el valor p unilateral ajustado por Holm.

| Clase reservada | Notas evaluables | Acierto | Control | p ajustado |
|---|---:|---:|---:|---:|
| Error factual | 76 | 68,73 % | 66,56 % | 0,30825 |
| Contexto faltante | 117 | 67,01 % | 63,18 % | 0,005 |
| Afirmación sin verificar | 32 | 64,80 % | sin variación | — |
| Varios motivos | 301 | 71,51 % | 58,11 % | 0,00125 |
| Contenido no engañoso | 46 | 62,77 % | sin variación | — |

Como sensibilidad posterior, conservamos por tuit la nota de menor identificador
y volvemos a entrenar. Contexto faltante y varios motivos mantienen la señal
(p ajustado de 0,009 y 0,00125). La segunda clase combina distintos motivos
y tiene mayor cobertura. Evitamos atribuirle una propiedad intrínseca.

## C2 · ¿Se transfiere la división al trimestre siguiente?

Al entrenar en enero–marzo y evaluar abril–junio quedan 89 notas evaluables
de 1.647, con 346 votos utilizables. Solo varios motivos supera el control
al 5 % tras el ajuste (49 notas, 65,46 % frente a 57,23 %, p = 0,0225).
Con una nota por tuit quedan 36 notas en esa clase y la diferencia se reduce
a 61,78 % frente a 55,83 % (p = 0,06875). Los pares de notas que admiten
un intercambio inicial bajan de 14 a 7. La persistencia sigue abierta.

En los [resultados completos](birdwatch-transfer.csv) y la
[sensibilidad](birdwatch-one-note.csv), common_pairs cuenta pares de notas
con al menos dos evaluadores comunes y movable_pairs aquellos que permiten
intercambiar signos manteniendo márgenes al inicio. Cuando fixed_sd es cero,
el valor p de 1 indica una prueba sin capacidad de distinguir el resultado.
rate_only agrupa según frecuencia de acuerdo en entrenamiento conservando
los tamaños de los bandos y promedia 100 desempates. strata_mean permuta
bandos dentro de intervalos de frecuencia de 20 puntos porcentuales y de
actividad (5–9, 10–19, 20–49 y 50 o más). Holm se aplica por diseño y control.

## Siguiente contraste y reproducción

Para probar transferencia temática necesitamos los
[hilos de DerStandard](https://doi.org/10.1038/s41597-026-07267-3).
El acceso al corpus y a [OSF](https://osf.io/ey5ct/) devolvió HTTP 403 en
este entorno. Proponemos reservar temas e hilos completos, igualar volumen
y comprobar primero cuántos actores coinciden y cuántos intercambios son
posibles. Esto permitiría distinguir una división compartida de dos
debates igualmente alineados con protagonistas diferentes.

Desde la raíz del proyecto con el entorno de investigación activo y
Matplotlib para la figura, ejecutar los siguientes comandos. Los programas
descargan las fuentes versionadas. Los CSV contienen solo agregados.

```bash
python -m scripts.fraxanet
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_transfer > docs/research/birdwatch-transfer.csv
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_transfer --one-note > docs/research/birdwatch-one-note.csv
python -m scripts.plot_fraxanet
```

## Extensión temática exploratoria · protocolo previo al cálculo de aciertos

A partir de los resúmenes en inglés de las notas, usar el diccionario de
[scripts/birdwatch_topics.py](../../scripts/birdwatch_topics.py) sin enlaces.
Excluir tuits con más de un tema y notas sin coincidencias. El recuento
previo arroja 3.219 votos en pandemia, 2.135 en elecciones, 1.030 en policía,
326 en migración y 355 en armas. Etiquetamos el texto de la nota y no
disponemos del texto original de todos los tuits. Los cinco temas provienen
de la misma plataforma que el análisis anterior y no son una réplica independiente.

Aplicar el protocolo anterior con los cinco temas, en el semestre y entre
trimestres. En la prueba temporal excluir tuits presentes en ambos trimestres
incluso si alguna nota carece de etiqueta. Repetir con una nota por tuit y,
por separado, sin pandemia para comprobar la dependencia de la capa con más
votos. Mantener Holm dentro de cada diseño y considerar las repeticiones
análisis de sensibilidad. Registrar también los casos sin variación.

## Transferencia entre temas en Birdwatch

En enero–junio de 2021, las divisiones estimadas en los otros cuatro
temas anticipan coincidencias en **elecciones, pandemia y policía**.
De 7.065 evaluaciones clasificadas en 1.387 notas, se puntúan 1.418 votos
en 276 notas divididas. El resultado se refiere a esta selección de
evaluadores recurrentes. El diccionario puede confundir usos de palabras
como «border» o «mask» y omitir alusiones indirectas. No hubo validación
humana de las etiquetas.

| Tema reservado | Notas evaluadas | Acierto por nota | Control fijo | Diferencia en puntos | p Holm |
|---|---:|---:|---:|---:|---:|
| Elecciones | 79 | 84,97 % | 69,77 % | +15,20 | 0,008 |
| Pandemia | 96 | 73,57 % | 64,05 % | +9,52 | 0,0025 |
| Policía | 59 | 74,42 % | 67,16 % | +7,26 | 0,01125 |
| Armas | 28 | 76,56 % | 73,36 % | +3,20 | 0,3115 |
| Migración | 14 | 76,07 % | sin variación | — | — |

En los [contrastes de sensibilidad](birdwatch-topics.csv), las tres
asociaciones se mantienen con una nota por tuit. Al retirar pandemia y
reentrenar, elecciones y policía superan el control fijo (p ajustado de
0,003 y 0,02775). Para elecciones, el control alternativo por estratos
arroja p ajustado de 0,206 sin pandemia. Los paneles de actores cambian
con las exclusiones. No podemos aislar el efecto de retirar esa capa.

### ¿Basta recordar parejas que ya habían votado juntas?

Añadimos este análisis **después** de observar la transferencia temática.
En cada tema reservado puntuamos únicamente pares sin una sola nota común
en los otros cuatro temas. Pueden haber interactuado fuera de la muestra.
El modelo conserva las relaciones indirectas de cada actor. Ahora agrupamos
las observaciones pareja–nota y promediamos la sensibilidad para coincidencias
y discrepancias. Una nota con muchas parejas pesa más que en la tabla anterior.
Aplicamos los mismos intercambios de votos y recalculamos el estadístico en
cada paso, con 0,5 si falta una clase y Holm para los cinco temas.

| Tema | Parejas distintas sin historia común | Acierto agrupado | Control fijo | p Holm |
|---|---:|---:|---:|---:|
| Elecciones | 432 | 77,51 % | 64,61 % | 0,006 |
| Pandemia | 312 | 75,72 % | 62,83 % | 0,0025 |
| Policía | 394 | 71,14 % | 64,72 % | 0,004 |
| Armas | 145 | 75,80 % | 74,78 % | 0,3115 |
| Migración | 90 | 79,75 % | sin variación | — |

El [contraste de parejas](birdwatch-new-pairs.csv) muestra que la repetición
directa de parejas es insuficiente para explicar los tres resultados. Cada
exclusión estima sus propios bandos. Queda por determinar si una única
partición predice simultáneamente varios temas reservados.

### Persistencia y alcance

De enero–marzo a abril–junio solo se puntúan 51 notas. En elecciones (13)
y policía (26) los valores p ajustados son 0,269 y 0,424. En los otros tres
temas el control fijo no varía. No podemos establecer persistencia ni
disolución. Los temas pertenecen al debate público en una sola plataforma.
La generalización fuera de la política requiere otra fuente.

Para reproducir los dos CSV con las fuentes indicadas arriba, ejecutar

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_topics > docs/research/birdwatch-topics.csv
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_new_pairs > docs/research/birdwatch-new-pairs.csv
```

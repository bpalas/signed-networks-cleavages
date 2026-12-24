# 05 · Descubrimiento temático y comunidades con neutrales

## Protocolo exploratorio antes de comparar resultados

Se revisaron el esquema y los tamaños de las muestras. Separamos tres
preguntas para evitar elegir temas porque reproducen la división esperada.

1. **Recuperación temática.** Solo texto. Ajustar el vocabulario y los
   modelos en entrenamiento. Comparar K-means con TF-IDF, LSA más K-means,
   NMF y LDA con 4, 6 o 9 grupos y tres semillas (51, 52, 53). Elegir k por
   familia y la familia ganadora por información mutua ajustada (AMI) media
   en validación. La AMI descuenta coincidencias esperables por azar. Informar
   además precisión, exhaustividad y F1 de pares de documentos y la proporción
   del grupo mayor. Un único grupo puede obtener alta exhaustividad sin
   descubrir temas. Los rótulos externos son referencias imperfectas.
2. **Predicción de acuerdos.** Formar una red por tema descubierto, sin
   usar votos futuros. Comparar las cuatro familias seleccionadas y una
   sola red sin temas. Por economía, para esta etapa usar la semilla 51
   fijada aquí. Comparar eje espectral regularizado, eje con 20 % de menor
   magnitud sin asignación y PCD con dos penalizaciones. Comparar abstención
   omitida y como posición intermedia. Medir en cada votación futura acierto
   balanceado al predecir coincidencia u oposición entre votos sí/no. Dar
   medio punto por pareja sin pronóstico. Promediar por votación, solo cuando
   existan ambas clases. Elegir en validación la mejor combinación temática
   y el mejor control sin temas por separado. Comparar en prueba con
   intervalos descriptivos pareados remuestreando meses (1999 réplicas).
   No reajustar al pasar a prueba. Para Chile usar los cuatro cruces del
   experimento 04 como comparación retrospectiva solo de comunidades.
3. **Neutralidad de actores.** En redes sintéticas con verdad conocida medir
   F1 de neutrales y clasificación de bandos con etiquetas orientadas.
   Una abstención no demuestra neutralidad permanente. Los datos reales
   permiten evaluar predicción y cobertura, no verificar quién es neutral.

ONU 1980–2004 / 2005–11 / 2012–19. Parlamento Europeo desde julio de 2019
hasta 2021 / 2022 / enero de 2023 a mayo de 2024. Una sola categoría de
referencia por evento. Conservar la primera aparición de cada texto
normalizado de tres palabras o más, eliminando cifras y puntuación. Omitir
metadatos de agenda al final de las descripciones ONU. Eliminar duplicados
exactos reduce la muestra, sobre todo en la ONU. Pueden quedar paráfrasis.

## Resultados en documentos posteriores

Los cuatro métodos eligieron nueve grupos en ambos conjuntos. Es el extremo
de la grilla explorada. La tabla muestra medias de tres semillas en prueba.
La precisión es la fracción de pares agrupados juntos que comparten categoría
de referencia. La exhaustividad es la fracción recuperada de todos los pares
de la misma categoría. «Elegido» identifica el método que obtuvo la mayor
AMI en validación entre las cuatro familias.

| Muestra | Método | AMI | Precisión | Exhaustividad | F1 |
|---|---|---:|---:|---:|---:|
| ONU | K-means | 0,369 | 43,0 % | 42,1 % | 0,413 |
| ONU | LSA + K-means (elegido) | 0,468 | 58,9 % | 39,7 % | 0,469 |
| ONU | NMF | 0,500 | 67,5 % | 39,1 % | 0,495 |
| ONU | LDA | 0,303 | 48,4 % | 26,8 % | 0,344 |
| PE | K-means | 0,163 | 22,0 % | 44,7 % | 0,294 |
| PE | LSA + K-means | 0,167 | 23,7 % | 39,3 % | 0,293 |
| PE | NMF (elegido) | 0,133 | 26,4 % | 24,3 % | 0,253 |
| PE | LDA | 0,105 | 28,4 % | 17,7 % | 0,218 |

La mayor precisión observada en el Parlamento Europeo (PE) corresponde a LDA,
que solo recupera el 17,7 % de los pares afines. K-means concentra en promedio
el 61,0 % de los textos europeos de prueba en un único grupo. La elección
hecha en validación no maximiza la AMI final en ninguno de los dos conjuntos.
Estas diferencias descriptivas no permiten declarar un ganador universal.

El entrenamiento, validación y prueba contienen 561/90/59 documentos de la
ONU y 413/193/398 del PE. La referencia de la ONU pasa de seis categorías a
cinco en prueba. En prueba, 2 y 13 documentos respectivamente quedan sin
términos del vocabulario. Se conservan con la asignación por defecto de cada
modelo. Los textos de entrenamiento alimentan unigramas y bigramas con
presencia en dos documentos como mínimo y en el 95 % como máximo, excluyendo palabras vacías inglesas.
K-means usa diez inicios. LSA reduce a 32 dimensiones y normaliza por fila.
NMF usa actualizaciones multiplicativas sobre TF-IDF. LDA usa conteos.

## ¿Sirve separar temas para anticipar acuerdos?

| Prueba | Control sin temas | Con temas | Cobertura sin / con temas | Cambio en puntos e intervalo descriptivo del 95 % |
|---|---:|---:|---:|---:|
| ONU, 49 votaciones | 73,6 % | 72,5 % (NMF) | 98,1 / 89,4 % | −1,15 [−5,59 a +2,99] |
| PE, 398 votaciones | 67,8 % | 66,3 % (LDA) | 85,5 / 85,0 % | −1,48 [−2,40 a −0,68] |

La selección predictiva usa el acierto de validación. Es independiente de la
selección por AMI. En ambos controles ganó el eje espectral omitiendo
abstenciones. Para las capas temáticas también ganó el eje, omitiendo
abstenciones en la ONU y tratándolas como posición intermedia en el PE. En
la ONU el acierto condicionado a emitir pronóstico sube de 74,1 a 75,8 %,
pero cae la cobertura. Diez resoluciones de prueba no tienen ambos tipos de
pares. Los intervalos usan 13 y 15 meses observados respectivamente y solo
reflejan la variación entre meses con modelos fijos. Hay votantes comunes
y correlación temporal. No se han probado múltiples particiones temporales.

### Comunidades y tratamiento de neutrales

Las ausencias nunca cuentan como votos. Calculamos el producto de los
residuos de los votos centrados por decisión (sí +1, no −1, abstención 0
u omitida), con diagonal cero. Requerimos cinco participaciones válidas
por actor en la capa de entrenamiento. Un actor sin datos suficientes
queda sin pronóstico, sin atribuirle neutralidad política. En prueba solo
se evalúan parejas con dos votos explícitos sí/no. Una pareja sin pronóstico
recibe medio acierto. La cobertura es la proporción de parejas con pronóstico.

En cada red se normaliza el grado absoluto medio de los nodos activos a
uno. Se usa el eje espectral regularizado, un corte en el percentil 20
de su magnitud (incluidos empates) y dos búsquedas locales PCD inicializadas
en el eje con α=1 y β=0,10/n o 0,35/n, n igual al número de nodos activos.
PCD permite dejar actores fuera de ambos grupos. Conservamos el mejor
movimiento individual estricto, hasta converger o completar 50 barridos.
No se exige que cada grupo ocupe una fracción fija en PCD.

| Método | ONU sin temas¹ | PE sin temas¹ | Chile 04 | Cobertura Chile | F1 neutral sintético |
|---|---:|---:|---:|---:|---:|
| Eje | 73,6 % | 67,8 % | 63,7 % | 100 % | 0,000 |
| Eje con corte | 67,5 % | 64,2 % | 62,3 % | 75,6 % | 0,493 |
| PCD 0,10/n | 72,1 % | 67,6 % | 61,6 % | 83,6 % | 0,263 |
| PCD 0,35/n | 68,0 % | 55,1 % | 59,5 % | 50,7 % | 0,578 |

¹ Abstenciones omitidas. Las 80 configuraciones predictivas están en el CSV.
En Chile reutilizamos los 12 cruces del [04](../04.md) con su red de signos
original y los mismos casos evaluables. La tabla de la tesis no incluye
textos ni relaciones neutrales observadas. No podemos validar descubrimiento
de temas en ella. El contraste de Chile es contemporáneo y no se debe
promediar con las dos pruebas temporales.

Las 120 redes sintéticas tienen 240 nodos, probabilidad de enlace 0,08,
dos bandos iguales entre actores no neutrales, 10 o 30 % de neutrales y
10 o 30 % de inversiones aleatorias. Las aristas que tocan un neutral
reciben signo al azar. Hay 30 redes por combinación. Con 10 % de neutrales,
PCD 0,35/n pasa de F1 0,817 a 0,272 cuando las inversiones suben de 10 a
30 %. El eje sin corte no identifica neutrales en estas simulaciones.
La recuperación de neutrales y el acierto predictivo favorecen métodos
distintos. Ningún resultado identifica neutralidad real en personas o países.

## Decisión

Mantener el eje sin separación temática como control predictivo. Para
investigar si el problema es la fragmentación de la muestra, el próximo
contraste debería comparar con particiones aleatorias de igual tamaño y
una combinación del eje global y el eje temático ajustada en validación.
Evaluar en periodos nuevos antes de elegir una variante por sus resultados
de prueba. Chile v5 y el DOI de Dataverse no forman parte de esta corrida.

## Reproducir

- [ONU, Voeten mediante TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23). Votaciones completas, sin enmiendas ni párrafos, resolución única y una categoría.
- [Parlamento Europeo, HowTheyVote.eu](https://github.com/HowTheyVote/data/releases/tag/2026-12-19). Primera votación principal elegible por procedimiento, título de procedimiento y un único código OEIL de primer nivel. [Condiciones](https://howtheyvote.eu/about).
- [URLs y sumas de control de los archivos](sources.json). Se guardan localmente las fuentes, textos y votos. En el informe se incluyen resultados agregados.
- [Red pública de Chile y ubicación](../../c2-pilot.md). Para correr solo los dos corpus de votaciones bastan los dos primeros módulos.

Desde la raíz, con Python 3.12 y uv, se empleó scikit-learn 1.7.2 y NumPy 2.3.5.

```bash
uv pip install -e '.[topics,dev]' 'numpy==2.3.5'
export PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
.venv/bin/python -m scripts.panel_topics
.venv/bin/python -m scripts.panel_communities
.venv/bin/python -m scripts.panel_controls
.venv/bin/python -m pytest -q tests/test_panel_benchmark.py
```

[Medias por modelo](summary.csv) · [Cobertura](topics-coverage.csv) · [Validación temática](topics-validation.csv) ·
[Prueba temática](topics-test.csv) · [Comunidades](communities.csv) ·
[Diferencias](differences.csv) · [Chile](chile.csv) · [Sintéticos](synthetic.csv)

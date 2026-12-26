# The Predictive Memory of Social Conflict: Global Cleavages Beyond Local Structural Balance

**Prueba de alcance adicional.** ¿El eje histórico mejora el pronóstico sobre asuntos reservados cuando los dos actores nunca aparecieron juntos ni compartieron vecinos en el registro previo? El resultado es **indeterminado** en la red pública chilena. La muestra con afiliación fechada de ambos extremos y sin vecinos comunes está vacía. Esto limita la prueba incremental y deja intacta la [pregunta sobre la existencia de un clivaje](cleavage.md).

## Qué cambió respecto del piloto

La [auditoría inicial](memory-audit/README.md) encontró 118 observaciones sin vecinos comunes en el grafo de entrenamiento. Ahora la exclusión usa la topología histórica desde 2014 en **todos** los temas, antes de eliminar empates. Los temas reservados aportan solo presencia para excluir casos. Los signos de esos temas no intervienen en el ajuste. El universo son los identificadores observables, sin garantía de que se reconozcan todos los alias ni exposiciones anteriores a 2014.

Quedan 67 observaciones evaluables con el núcleo de grado mínimo cinco. Como sensibilidad posterior, extendimos una vez los bandos a quienes tienen una mayoría firmada entre sus contactos del núcleo. Los empates quedan sin asignar. Esto lleva a 699 observaciones pareja–tema. Cambia la población, por lo que se informan ambos análisis. La [derivación](cleavage-memory.md) explica la regla y la diferencia entre valor predictivo e información condicional.

| Evaluación | Tema | Candidatas sin vecinos | Con ambos actores conocidos | Núcleo | Extensión, positivas / negativas | BA del eje extendido | Ganancia Brier sobre el modelo local, rango central del 95 % |
|---|---|---:|---:|---:|---:|---:|---:|
| 2018–21 | Pensiones | 1.565 | 622 | 42 | 124 / 342 | 59,3 % | +0,0081 [−0,0028 a 0,0168] |
| 2018–21 | Seguridad | 375 | 62 | 6 | 17 / 26 | 53,3 % | +0,0002 [−0,0310 a 0,0239] |
| 2022–25 | Pensiones | 632 | 189 | 11 | 42 / 109 | 60,4 % | +0,0059 [−0,0246 a 0,0323] |
| 2022–25 | Seguridad | 251 | 57 | 8 | 9 / 30 | 55,6 % | +0,0086 [−0,0441 a 0,0546] |

La BA puntúa el producto de los bandos sin calibración. La ganancia mide la reducción del error cuadrático medio de las probabilidades de acuerdo cuando se añade ese producto a una regresión logística. Las cuatro ganancias frente al modelo local son positivas en la extensión, pero los cuatro rangos incluyen el cero. El [CSV completo](predictive-memory.csv) conserva también el núcleo, los rivales y todas las parejas nuevas, incluidas las que comparten vecinos. En estas últimas muestras más amplias, el resultado más favorable para la extensión se da en pensiones 2018–21. Añadir el eje mejora Brier en 0,0061 frente al modelo local y en 0,0034 al controlar también por caminos de tres pasos. Este resultado exploratorio no confirma la hipótesis más exigente.

### Ajuste y controles

- Se reservan a la vez pensiones y seguridad. El origen son los cuatro años anteriores a cada evaluación. Para ajustar coeficientes, con los dos primeros años se construyen variables y bandos, y se puntúan en los dos últimos años parejas nuevas en los demás temas, excluyendo cualquier registro previo al corte interior. El modelo se calibra en parejas nuevas con y sin vecinos. Para la evaluación se reestiman las variables y bandos con todo el origen. Se conservan los coeficientes. Ningún signo futuro o reservado entra en la calibración.
- Las dos regresiones usan las mismas filas, estandarización aprendida en calibración y penalización L2 unitaria sobre la suma de pérdidas, sin penalizar el intercepto. La ampliada añade solo el producto de los dos bandos. El control **local** combina los grados ordenados, las tasas positivas suavizadas con un caso de cada signo y los recuentos de caminos de dos pasos concordantes y discordantes. Se usa logaritmo de uno más el conteo en grados y caminos. **paths** añade el seno hiperbólico inverso de la suma firmada de caminos de longitud tres. En parejas no adyacentes esos recorridos sin bucles son caminos simples.
- **retrospective** añade a las variables locales la coincidencia de polo de la tesis. Esa etiqueta aprovecha la trayectoria completa. Solo es un diagnóstico. **dated** parte de **paths** y añade coincidencia de partido, coalición y pertenencia de la coalición al gobierno. Cada comparación se restringe a casos completos. Nunca se tratan dos ausencias de etiqueta como una coincidencia.
- En cada celda se varía la composición 2.000 veces mediante pesos exponenciales independientes por actor y el producto de ambos pesos por pareja. El denominador se recalcula en cada réplica. Los pesos son comunes a ambos predictores. Los percentiles describen sensibilidad con ajuste fijo. No cubren incertidumbre del entrenamiento, extracción ni dependencia por noticia. Las celdas sin ambos signos conservan recuentos y quedan sin medidas comparativas.
- Se informa la fracción evaluada de todas las candidatas y de las que tienen dos extremos con grado firmado positivo en valor absoluto. Por transparencia, la columna de cribado aplica a las primeras los mínimos propuestos en [B2](https://github.com/bpalas/signed-networks-cleavages/pull/37), 50 % de cobertura y 30 por signo. No se ejecutó el protocolo B2 completo ni se certificó potencia. En la extensión sin vecinos se cubre entre 68,4 % y 79,9 % de las parejas con ambos actores conocidos. Aun con este denominador, seguridad tiene pocos acuerdos.

### Afiliación fechada y límites

La [copia de datos abiertos de la Cámara](https://github.com/elaval/datos-abiertos-camara/blob/063c6a8b38e0b63252a2356032bb04f0beb7c467/data/diputados.json) y las [reglas de B10](https://github.com/bpalas/signed-networks-cleavages/commit/df63b2d3bc48d64a52fea8d9b419e4d398c57caa) permiten un control parcial en la red pública. Se exige que la militancia cubra el 1 de octubre de 2015 o 2019 en calibración y de 2017 o 2021 al pronosticar. Se excluyen nombres ambiguos, conflictos de fuente, fechas incompatibles y partidos sin regla. Los independientes sin pacto no aportan datos de coalición. Se unen grafías de un mismo identificador de la Cámara documentadas al corte antes de filtrar historia y entrenar. Las coincidencias de nombre no descartan homónimos fuera de la Cámara. Las fuentes reconstruyen fechas retrospectivamente.

Con afiliaciones para ambos extremos, las cuatro celdas de parejas nuevas tienen 53, 4, 77 y 24 casos en el orden de la tabla. Las cuatro se vacían al excluir vecinos comunes. La Cámara cubre una fracción seleccionada de la élite. Sería incorrecto inferir que la afiliación explica todo o que el eje la supera. Para repetir esta prueba se necesita una fuente con afiliación documentada también para actores periféricos y suficiente cobertura de ambos signos. Conviene medir esa cobertura antes de examinar aciertos.

### Relación con el experimento 09

El informe paralelo del equipo indica que el experimento 09 no cumplió sus reglas en Chile tras corregir el remuestreo, y que en varios dominios los caminos de cinco pasos rindieron de manera similar al eje. Sus unidades y sus rivales son distintos. Esta corrida no reproduce sus tablas, no modifica aquellas reglas y no reemplaza el resultado original. El cambio de foco del paper se propone **después** de observar esos análisis. Cualquier confirmación requiere datos independientes.

## Reproducción

Con la [tesis pública en 2740211](https://github.com/bpalas/signed-cleavage-chile/tree/2740211) como carpeta hermana y desde la raíz del proyecto, los siguientes comandos producen solo agregados para publicación. La fuente de la Cámara y la tabla de personas se conservan en rutas ignoradas por Git.

```bash
export OPENBLAS_NUM_THREADS=1
mkdir -p data/raw/chamber
curl -fsSL https://raw.githubusercontent.com/elaval/datos-abiertos-camara/063c6a8b38e0b63252a2356032bb04f0beb7c467/data/diputados.json -o data/raw/chamber/diputados.json
python -m scripts.chamber_reference --network ../signed-cleavage-chile/data/mart/signed_network.parquet --chamber data/raw/chamber/diputados.json --output data/interim/chamber.csv
python -m scripts.predictive_memory --affiliations data/interim/chamber.csv > docs/research/predictive-memory.csv
python -m pytest tests/test_predictive_memory.py
```

Sin la opción de afiliaciones se omite la rama fechada. El adaptador opcional `--v5` usa los archivos privados verificados y acepta con `--affiliations` la tabla B10 por identificador del padrón. Aplica la regla de titulares del piloto, conserva solo la primera copia de cada cuerpo normalizado para el ajuste y la puntuación, y toma mayoría por artículo y luego por pareja. Para las exclusiones históricas conserva también artículos descartados, empates y relaciones neutras entre miembros del padrón. El adaptador se probó en datos sintéticos. Aquí no se ejecutó sobre el corpus privado. El Parquet público no permite deduplicar textos ni comprobar solapamientos semánticos.

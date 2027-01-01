# Estudio 16 · DerStandard · Protocolo del análisis secundario

**Pregunta.** ¿Qué magnitud de discrepancia entre dos estimaciones de los bandos coexiste con una señal predictiva en dos secciones omitidas del ajuste? ¿Qué cambia al usar votos directos hacia autores? Se documenta el cálculo antes de ejecutarlo sobre agregados cuyos resultados históricos ya se conocían. Es un análisis exploratorio de G3. No confirma G2 ni identifica un umbral poblacional de recambio.

## Posiciones de votantes y acierto simultáneo

Partimos de las dos tablas publicadas de [persistencia](../../research/derstandard-persistence.csv) y [ampliación](../../research/derstandard-persistence-extra.csv) de la revisión [da6f3aa](https://github.com/bpalas/signed-networks-cleavages/tree/da6f3aae8645d3913fa4a5e804b83e7a2f9a0c2c). Usamos exclusivamente los 11 trimestres de archivo de 2019 T2 a 2021 T4, con origen en 2019 T1. Cada par de secciones aporta una comparación por trimestre. Los pares son política nacional e internacional, y deporte y web.

La [estimación original](../../../scripts/derstandard_persistence.py) excluyó las dos secciones del ajuste en cada fecha, estimó los bandos a partir de los otros cuatro temas y exigió al menos 20 votos en cada uno de los seis. Se comparan las personas comunes al origen y al trimestre evaluado, clasificadas en ambos. La elegibilidad usa actividad futura. El panel varía entre trimestres. El signo a predecir es coincidencia de dos votantes en un comentario. La persona que sale del panel no cuenta como cambio de bando.

1. La columna de coincidencia de bando $c$ tiene seis decimales y admite invertir las etiquetas. La distancia observada es $1-c$. El número publicado de votantes $N$ es un máximo para el número $n$ de clasificados en ambas fechas. Para $2\le n\le N$ y $0\le k\le n/2$, conservar las soluciones enteras con $|1-k/n-c|\le 0{,}5\cdot10^{-6}$. Informar los extremos de $n$ y del porcentaje de parejas cuyo producto de signos cambia, calculado sobre **todas** las parejas del panel clasificado.

$$
q(n,k)=\frac{k(n-k)}{\binom n2}.
$$

   Solo cambian las parejas que cruzan el conjunto de $k$ personas. Las cotas recogen redondeo y denominador desconocido, sin cuantificar el error de estimación. Como referencia de ese error informar la diferencia entre concordancia de mitades dentro de una fecha y entre fechas. Son promedios de mitades de artículos con coberturas que pueden diferir. No restar esa diferencia para estimar cambios individuales verdaderos.

2. Comparar con el [control histórico](../../research/derstandard-persistence.md). El acierto balanceado con bandos congelados se mide en comentarios con ambos signos y al menos tres votantes clasificables, con igual peso por hilo. Usar el mayor de los dos valores p originales del contraste de márgenes fijos en cada comparación y reajustar Holm sobre las 22 comparaciones. Exigir además en **ambas** secciones al menos 0,02 de ventaja sobre ese nulo y ventaja positiva sobre tasas de origen. Informar todos los trimestres y, en los que cumplen, el máximo de $1-c$ observado. Este máximo describe los casos disponibles. Los trimestres comparten personas y el acierto pondera de otra forma que $q$.

## Contraste secundario de votos directos hacia autores

Usar las 16 secciones publicadas de [alineación por tasas](../../research/derstandard-align-rates-sections.csv), cada una con al menos 200.000 votos en el panel 2014–2021. En el [procedimiento original](../../../scripts/derstandard_align.py) los votos dirigidos se ajustan por negatividad del votante y rechazo recibido por el autor. Se agregan ambas direcciones para estimar grupos en parejas con tres votos o más. El panel exige actividad en los ocho años.

- Medir en cada sección la discordancia de asignaciones entre el ajuste completo y el que omite esa sección, menos la discordancia de retirar al azar un volumen esperado equivalente. Cada comparación usa la intersección de clasificados de sus dos ajustes. Los denominadores pueden diferir y solo hay una retirada de control por sección.
- Contar en cuántas secciones la alineación ajustada al omitir el tema supera el máximo de diez permutaciones entre personas con actividad comparable y también es positiva al llevar los bandos de los archivos de 2014–2017 a 2018–2021. Resumir por separado en cuántas la discordancia supera la del control de volumen. Las diez permutaciones dan una referencia descriptiva. La elección de panel y el ajuste de tasas utilizan información posterior.

El voto individual carece de fecha. Los períodos son los de los archivos y no garantizan una separación temporal exacta. Las dos partes usan definiciones de pareja distintas y no se agrupan. Se conservan las [limitaciones del análisis previo](../../research/derstandard-align.md). No hay microdatos en esta réplica, por lo que queda abierta la comprobación del óptimo de 15A y de su margen de perturbación.

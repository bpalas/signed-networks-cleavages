# Piloto 11 · Un eje histórico frente a dos asuntos futuros

**Diseño exploratorio.** Se registra antes de calcular esta combinación. Ya conocemos la cobertura, los recuentos de decisiones divididas y [resultados previos de la Corte](../research/margins.md), incluida la antigua reserva. No hay confirmación nueva. Este piloto prueba que la arquitectura separa estimación, pronóstico e inferencia. No decide por sí solo la existencia de un clivaje.

## Qué observación podría contradecirnos

Que cuatro temas alineados y persistentes no transfieran a otros dos. El [contraejemplo de capas cruzadas](../research/cross-domain.md) exige dos controles sintéticos con pasado idéntico y destinos diferentes. Añadir un caso de rotación, uno de ejes empatados y otro sin contraste de signos. Un eje ambiguo o un nulo inmóvil dejan la prueba sin decidir.

## Ventanas, población y unidad reservada

SCDB 2015, vía el adaptador existente de [votaciones](../../scripts/vote_replication.py). Cada decisión se representa una vez por juez mediante mayoría o disidencia. La ausencia queda sin voto. El identificador de caso debe pertenecer a una sola combinación de período y tema.

| Serie | Historia previa | Origen | Prueba |
|---|---|---|---|
| A | 1995–1996 | 1997–1999 | 2000–2004 |
| B | 2010 | 2011 | 2012–2014 |

Usar las seis áreas del [estudio anterior](../research/judicial-holdout.csv). Ensayar las 15 exclusiones dobles por serie, conservando las 30 incluso si faltan datos. Dentro de cada ensayo se eliminan los dos temas de **toda** la historia de ajuste, elegibilidad, orden de actores y controles. Mismos jueces con voto explícito en cada una de las cuatro áreas de ambos períodos históricos. No seleccionar a quienes siguen activos a partir del futuro. Una decisión de prueba requiere ambas posiciones y al menos tres votos del panel. Informar cobertura sobre todos los casos del tema.

## Estimación y pronóstico congelado

1. En cada tema y período histórico, centrar los votos por decisión, dar residuo cero a ausencias, formar la matriz de productos y anular la diagonal. Estimar el [eje regularizado](../../scripts/un_transfer.py), centrarlo y normalizarlo en el panel. Cada área contribuye un proyector de peso 1/4. Registrar concentración, dimensión efectiva y brecha espectral. Ante empate numérico del eje principal, abstenerse.
2. La memoria histórica es el producto interno al cuadrado entre los consensos previo y de origen. El signo del consenso de origen predice igualdad de votos dentro y discrepancia entre bandos. Un cero recibe medio acierto. Usar la misma partición para ambos destinos. Medir como referencia de intensidad la fracción media de parejas discrepantes en las decisiones del origen. No es una prueba de antagonismo Cl1.
3. Comparar con una partición construida desde las tasas individuales de pertenencia a la mayoría en los cuatro temas del origen, con el tamaño del bando menor igualado al de la red y 100 desempates aleatorios. Publicar también la transferencia del eje previo sin actualizar. Ninguna referencia usa el voto de destino para predecir.
4. Medir acierto balanceado (BA) por caso, luego promediar por tema. Informar por par el menor exceso sobre el nulo y la menor ventaja sobre frecuencia. Diagnóstico descriptivo por serie de la asociación de esas ventajas con intensidad, concentración, memoria y su producto. Compartir capas, jueces y casos impide tratar las filas como réplicas independientes.

## Nulo y decisión del piloto

Por área, sobre las decisiones de prueba evaluables, aplicar la [trayectoria reversible](../../scripts/margin_transfer.py) con 1.000 posiciones, preservando máscara de participación, totales por juez y por caso. Semilla base 271828, orden de pares lexicográfico. El nulo usa resultados solo para evaluar. Un estadístico sin variación, una celda sin soporte o un eje indeterminado aportan p = 1 y se explicitan. El contraste conjunto toma el mayor valor p unilateral de las dos áreas y ajusta Holm sobre 30 pares. Registrar si el ajustado es ≤ 0,05 y ambos excesos son positivos. La ventaja sobre frecuencias se informa aparte. No interpretar un fallo como equivalencia.

La matriz futura de proyectores solo se admite como diagnóstico posterior. Queda prohibido elegir pesos, umbrales, temas o tamaño del panel con ella. El ensayo no permite concluir que la memoria añada valor predictivo sobre la intensidad. Eso exige validar un modelo de esa ganancia en otros orígenes y sistemas.

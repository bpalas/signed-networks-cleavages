# Dimensión temática y rotación del eje

[Protocolo y definiciones](dimensionality.md) · [Estimador](../../julia/SignedRoles/src/dimensionality.jl)

## Controles con mecanismo conocido

En cada tema estimamos las posiciones continuas sobre la red activa y las
centramos y normalizamos sobre los mismos actores en todos los periodos.
El índice de rotación vale cero para ejes iguales salvo signo y uno para
ejes ortogonales. La brecha de capa es la mínima distancia entre los dos
primeros autovalores de la Laplaciana normalizada entre los tres temas.

Medias sobre las semillas 0 a 9, con 400 actores, 3 temas y 8 periodos.
La transición programada ocurre entre t=3 y t=4. Los cuatro escenarios
estructurados comparten pares y perturbaciones de signo (15 % en esperanza).

| Escenario | Dimensión antes | Dimensión después | Rotación | Brecha de capa después |
|---|---:|---:|---:|---:|
| Estable | 1,112 | 1,111 | 0,056 | 0,2515 |
| C converge con A y B | 1,916 | 1,111 | 0,069 | 0,2515 |
| C se separa | 1,112 | 1,913 | 0,069 | 0,2515 |
| Todos cambian de eje | 1,112 | 1,111 | 1,000 | 0,2515 |
| Signos aleatorios | 2,979 | 2,983 | 0,998 | 0,0047 |

Al converger C, el acierto balanceado del predictor de referencia entrenado
en A y B del mismo periodo sube de 49,7 % a 85,1 % sobre C. Esa prueba
usa signos del eje de adyacencia sin normalizar, según el
[simulador](../../scripts/simulate_multiplex.py). La dimensión usa los tres
temas y describe su estado contemporáneo. Esta comparación comprueba el
mecanismo simulado, sin establecer capacidad de anticipar una transición.

La rotación por sí sola confunde ruido y realineamiento. En el control
aleatorio las direcciones de cada tema están mal determinadas. La brecha
sirve como diagnóstico y requiere calibración para cada tamaño y densidad.

## Noticias de Chile

Examinamos las 455 ternas posibles de los 15 temas en 11 transiciones
anuales consecutivas entre 2014 y 2025. Reconstruimos el signo por mayoría
superior al 60 % en cada año y tema. Con un vínculo por actor y capa,
459 de las 5.005 combinaciones tienen al menos 20 actores comunes y 352
los conservan en las componentes de mayor tamaño de las seis capas.
Con tres vínculos, cinco cumplen ambos requisitos, todas en 2020–2021.
El umbral de 20 es exploratorio. Las ternas se solapan y usan cobertura de
ambos años. Es un análisis retrospectivo sobre actores muy visibles.

### El sentido del cambio depende de la normalización

Comparamos las mismas aristas y el mismo panel por terna. Cada tema usa la
componente más grande y un voto por par retenido. La variante regularizada
sustituye el grado por el grado más el grado medio de la capa, tanto en la
adyacencia normalizada como al reescalar el vector. Reduce la influencia
relativa de nodos de grado bajo.

| Temas | Actores | Estándar 2020 → 2021 | Regularizada 2020 → 2021 |
|---|---:|---:|---:|
| Campaña, pensiones, partidos | 24 | 2,59 → 2,80 | 2,14 → 1,74 |
| Campaña, pensiones, proceso constituyente | 24 | 2,65 → 2,93 | 2,52 → 1,89 |
| Campaña, partidos, proceso constituyente | 25 | 2,50 → 2,95 | 2,17 → 1,81 |
| Pensiones, partidos, proceso constituyente | 29 | 2,20 → 2,90 | 2,57 → 1,92 |
| Pensiones, proceso constituyente, salud | 30 | 2,27 → 2,37 | 2,13 → 1,40 |

La inversión en las cinco ternas impide concluir si hubo convergencia o
fragmentación. En 2021, la menor brecha de capa por terna se ubica entre
0,0056 y 0,0059 con la normalización estándar. Su magnitud motiva revisar la
estabilidad de las direcciones antes de interpretar la rotación política.
El siguiente contraste debe elegir el estimador por recuperación de ejes
plantados bajo la topología chilena y por predicción de signos excluidos,
sin usar el sentido del cambio para elegir la normalización.

## Reproducir desde la raíz

Usar la versión de la tesis indicada en el protocolo. Los archivos de
datos quedan en directorios locales ignorados por Git. El script de Julia
usa los signos binarios de cada capa del archivo de temas. Las columnas
`gap` y `layer_gap` describen la brecha del consenso y la mínima de las
capas, respectivamente. La rotación del primer periodo queda indefinida.

```bash
.venv/bin/python scripts/simulate_multiplex.py --save-all
julia --project=julia/SignedRoles julia/topic_dimensions.jl results/dimensions.csv data/processed/synthetic/multiplex-*-s[0-9].edges.arrow
.venv/bin/python scripts/topic_overlap.py ../signed-cleavage-chile/data/mart/signed_network.parquet --transitions --export > results/transitions.csv
TOPIC_MIN_DEGREE=3 julia --project=julia/SignedRoles julia/topic_dimensions.jl results/chile-dimensions.csv data/processed/chile_panels/chile-2020-*.edges.arrow
TOPIC_MIN_DEGREE=3 TOPIC_REGULARIZED=true julia --project=julia/SignedRoles julia/topic_dimensions.jl results/chile-regularized.csv data/processed/chile_panels/chile-2020-*.edges.arrow
```

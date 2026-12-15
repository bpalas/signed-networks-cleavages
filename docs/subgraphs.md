# Tamaño frente a dominio: subgrafos locales (2026-12-15)

## Pregunta

En `docs/predict-cleavage.md` el tamaño (log n) aparece como predictor
negativo del eje, pero está confundido con el dominio: las redes grandes son
casi todas en línea. ¿Las redes en línea no tienen eje por ser grandes, o por
el tipo de relación?

## Diseño

`scripts/sample_subgraphs.py`: bolas BFS desde semillas al azar, con el orden
de vecinos aleatorio. Se toma el subgrafo inducido de n nodos, con 30 réplicas
por tamaño.

- **Redes en línea:** Slashdot, Epinions y Wikipedia RfA, con n de 25 a 3.200.
  Si el tamaño fuera la causa, sus vecindarios chicos tendrían eje.
- **Control:** Senado 108, con n = 25, 50 y 75. Si el eje es real, debe
  sobrevivir al submuestreo.

Cada réplica se evalúa con `julia/axis_count.jl` y `julia/triangle_balance.jl`.
Solo cuentan las réplicas informativas (al menos 40 % de aristas libres).

## Resultados

Fracción de réplicas informativas con eje y exceso de triángulos Δ (mediana):

| n | Senado | Slashdot | Epinions | Wikipedia RfA |
|---|---|---|---|---|
| 25 | **0,91** (Δ 0,30) | — | — | — |
| 50 | **0,83** (Δ 0,48) | — | — | 0,00 (Δ 0,00) |
| 75 | **1,00** (Δ 0,60) | | | |
| 100 | | 0,25 (Δ 0,01)* | 0,00 (Δ 0,01)* | 0,00 (Δ 0,01) |
| 200 | | 0,43 (Δ 0,12)* | 0,08 (Δ 0,03)* | 0,03 (Δ 0,02) |
| 400 | | 0,19 (Δ 0,12) | 0,06 (Δ 0,04) | 0,00 (Δ 0,04) |
| 800 | | 0,30 (Δ 0,15) | 0,04 (Δ 0,05) | 0,00 (Δ 0,05) |
| 1.600 | | 0,03 (Δ 0,10) | 0,03 (Δ 0,06) | 0,00 (Δ 0,07) |
| 3.200 | | 0,03 (Δ 0,11) | 0,00 (Δ 0,09) | 0,00 (Δ 0,07) |

\* menos de 15 réplicas informativas. "—": casi ninguna réplica informativa,
porque las bolas chicas en redes en línea son estrellas alrededor de un hub.
Datos en `results/2026-12-15-subgraphs/` (no versionado).

## Lectura

1. **El eje político sobrevive al achicar la red.** Con 25 senadores, el 91 %
   de las muestras informativas conserva el eje.
2. **Achicar las redes en línea no crea clivaje.** Wikipedia RfA y Epinions
   no tienen eje a ningún tamaño. Slashdot muestra ejes débiles en
   vecindarios de 200–800 nodos (19–43 %, λ₁/nulo ≈ 1,01–1,04) que
   desaparecen al crecer. Son facciones locales tenues, no un clivaje.
3. **El balance local tampoco es mayor en vecindarios chicos.** En las redes en
   línea Δ crece con n y llega a 0,07–0,11 recién a escala grande. El exceso
   de triángulos de la red completa es difuso, no concentrado en vecindarios.
4. **Conclusión: el tipo de relación determina el eje, no el tamaño.** El
   coeficiente negativo de log n en la meta-regresión es un confusor de
   dominio. La hipótesis de `docs/predict-cleavage.md` ("en redes grandes el
   balance se fragmenta en muchas comunidades") no se sostiene en vecindarios
   BFS. Lo que separa a las redes es la magnitud de Δ: 0,30–0,60 en el Senado
   incluso con 25 nodos, frente a 0,11 o menos en las redes en línea a
   cualquier tamaño.

## Cautelas

- Δ no queda fijo entre tamaños (también varía en el Senado), así que no hay
  comparación con Δ igual. El diseño muestra que los rangos de Δ no se
  superponen, no un efecto puro del tamaño.
- Las bolas BFS se sesgan hacia los hubs. Un muestreo por caminata aleatoria o
  por comunidades podría encontrar vecindarios más facciosos en Slashdot.
- Falta el sentido inverso: una red política grande. Candidatas:
  co-votación de la Cámara de Representantes o la red política chilena de la
  tesis.

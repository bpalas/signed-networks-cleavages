# ¿Se puede predecir si una red tiene eje de clivaje? (2026-12-15)

Dos partes: un umbral teórico probado en redes sintéticas, y una
meta-regresión sobre las redes reales con un predictor local y barato.

## 1. Umbral teórico (sintético)

En un modelo de dos bandos, cada arista lleva el signo s_i s_j con
probabilidad β. Para el modelo de bloques censurado, la teoría espectral
predice detectabilidad cuando c·β² > 1, con c el grado medio (Saade et al.
2015 `[verificar]`). Se probó sobre la grilla de `docs/power-and-axes.md`
(1.280 redes). Se cuenta como detección z > 2 y λ₁/nulo ≥ 1,05.

| c·β² | < 40 % libres | 40–80 % | > 80 % |
|---|---|---|---|
| 0 | 0,00 | 0,00 | 0,00 |
| 0,5–1 | 0,00 | 0,00 | 0,00 |
| 1–2 | 0,00 | 0,01 | 0,06 |
| 2–4 | 0,00 | 0,17 | 0,37 |
| > 4 | — | 0,27 | 0,78 |

- c·β² predice la detección con AUC 0,94, y con las aristas libres 0,95.
- El umbral efectivo es más alto que el teórico: hace falta c·β² ≳ 4 con más
  de 80 % de aristas libres. El nulo SCM absorbe parte de la señal (fija los
  grados con signo) y los grados son heterogéneos.

`scripts/synthetic_threshold.py`; salida en
`results/2026-12-15-power/grid_snr.csv`.

## 2. Predictor empírico: exceso de triángulos balanceados

En una red real β no se conoce. Un estimador local es el **exceso de
balance en triángulos sobre el nulo**:

Δ = media del producto de signos por triángulo − su esperanza bajo el SCM.

Con dos bandos y alineación β, Δ ≈ β³. Se calcula en `julia/triangle_balance.jl`
con el algoritmo de orientación por grado, O(m^1.5); corre en todas las redes,
incluida Wikiconflict con 13 M de triángulos.

Muestra: 28 redes informativas (al menos 40 % de aristas libres). Se excluyen
FF49 (artefacto, `docs/correlation-null.md`) y las redes de competencia
(signo inválido). Con eje: 11.

| Predictor | AUC (una variable) |
|---|---|
| Δ triángulos | **0,96** |
| log n (menor = eje) | 0,88 |
| Tipo de relación: pertenencia o afecto | 0,81 |
| Aristas libres | 0,80 |
| Grado medio c | 0,65 |

Regresión logística con validación dejando uno fuera (ridge 0,1):

| Modelo | AUC | Exactitud |
|---|---|---|
| Δ | 0,91 | 0,82 |
| Δ + log n | 0,91 | 0,86 |
| Δ + log n + tipo de relación | 0,90 | 0,89 |
| c + aristas libres (solo potencia) | 0,71 | 0,71 |

Errores del modelo Δ + log n:

- Eastern College: se predice eje y no lo tiene. Son 17 nodos y 14 triángulos.
- Bitcoin OTC: tiene eje y no se predice. Su potencia está en el límite (40 %
  de aristas libres) y sus ejes ya estaban marcados como poco confiables.
- Las redes craneales quedan cerca de 0,5.

`scripts/predict_features.py`, `scripts/predict_model.py`; salida en
`results/2026-12-15-predict/`.

## Lectura

1. **El clivaje global se puede predecir desde estructura local.** Basta
   contar triángulos y compararlos con el nulo de grados con signo. Las redes
   con eje tienen Δ ≥ 0,15 (política 0,43–0,78; facciones 0,26–0,74), y las
   de regulación tienen Δ ≤ 0,05 o negativo.
2. **El balance local no garantiza un eje global.** Las redes en línea
   (Slashdot, Epinions, Wikipedia, Reddit) tienen Δ positivo y muy
   significativo, de 0,07 a 0,16 sobre millones de triángulos, pero ningún eje.
   Con la relación Δ ≈ β³, Wikipedia RfA debería ser detectable (c·β² ≈ 5,3) y
   no lo es. El tamaño explica el resto (coeficiente negativo de log n): en
   redes grandes el balance se organiza en muchas comunidades locales, no en
   dos bandos. Esto concuerda con los ≥ 8 ejes débiles que Wikipedia RfA y
   Bitcoin OTC mostraban sin el umbral de efecto. Hay que reconciliarlo con
   la lectura clásica del balance estructural en estas redes (Leskovec et al.
   2010 `[verificar]`).
3. **La potencia sola no predice** (AUC 0,71): el eje no aparece por tener
   más datos, sino por la naturaleza de la relación.

## Cautelas

- Son 28 redes y 11 positivos. Los coeficientes son inestables y sirven para
  describir, no para predecir fuera de muestra con confianza.
- El tamaño y el dominio están confundidos: las redes grandes son casi todas
  en línea. Para separarlos hacen falta redes políticas grandes o redes en
  línea chicas, por ejemplo subgrafos.
- Δ ≈ β³ supone un solo par de bandos y signos independientes; con muchas
  comunidades Δ mide balance débil, no un eje.
- La etiqueta de cada red viene del mismo test SCM, así que Δ y la etiqueta
  comparten el nulo. Δ es local (triángulos) y el eje es espectral (global),
  pero no son independientes.

## Actualización: tamaño frente a dominio

El experimento de subgrafos (`docs/subgraphs.md`) descarta la explicación
por tamaño del punto 2. Vecindarios de 25 a 3.200 nodos de Slashdot,
Epinions y Wikipedia RfA no muestran eje y tienen un Δ aún menor; el Senado
conserva el eje con 25 nodos. El efecto de log n es un confusor de dominio:
lo que predice el eje es la magnitud de Δ, ligada al tipo de relación.

## Siguiente

- Una red política grande, para cerrar el sentido inverso del experimento
  de tamaño.
- Validar Δ ≈ β³ en la grilla sintética agregando el cálculo de triángulos.

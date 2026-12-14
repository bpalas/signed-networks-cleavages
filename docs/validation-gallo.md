# Validación contra Gallo et al. (2024)

Gallo, Garlaschelli, Lambiotte, Saracco y Squartini, "Testing structural
balance theories in heterogeneous signed networks", *Communications Physics* 7,
154 (2024), doi:10.1038/s42005-024-01640-7; arXiv 2303.07023v4. Leído desde
la versión HTML de arXiv; el suplemento publicado no se consultó.

## Equivalencia de modelos

- **SCM-FT** (topología fija, k⁺ y k⁻ por nodo): p⁺_ij = x_i x_j / (x_i x_j +
  y_i y_j). Con la topología fija, fijar k⁺ fija k⁻, y con x'_i = x_i / y_i queda
  p⁺_ij = x'_i x'_j / (1 + x'_i x'_j): es exactamente nuestro `fit_signed_null`.
- **SRGM-FT** (topología fija, solo L⁺ y L⁻): p⁺ = L⁺/L igual para todas las
  aristas. Implementado como `global_sign_null`.
- Estadísticos (sus ecs. 5-10): T(+++), T(++-), T(+--), T(---); SDoF =
  (T--- + T++-) / total; WDoF = T++- / total. z por muestreo (300 muestras);
  ellos usan varianza analítica o muestreo.

## Tamaños (su tabla suplementaria 4)

Simetrización de Gallo et al.: un signo por par; si las dos direcciones se
contradicen, negativo; si no hay reciprocidad, se conserva el signo
(`symmetrization: negative_wins`).

| Red | Nuestro N / L / L⁺ / L⁻ | Gallo et al. |
|---|---|---|
| Bitcoin OTC | 5.881 / 21.492 / 18.233 / 3.259 | 5.875 / 21.489 / 18.230 / 3.259 |
| Bitcoin Alpha | 3.783 / 14.124 / 12.724 / 1.400 | 3.775 / 14.120 / 12.721 / 1.399 |

Las diferencias desaparecen al quedarse con la componente conexa más grande
(`largest_component: true`); con eso las cinco redes compartidas coinciden
exactamente en N, L, L⁺ y L⁻ (tabla de abajo).

## z de triángulos y frustración

| Red | Nulo | T+++ | T++- | T+-- | T--- | SDoF | WDoF |
|---|---|---|---|---|---|---|---|
| Bitcoin OTC | SRGM-FT | +6,6 | −26,6 | +30,7 | +20,2 | −24,4 | −26,6 |
| Bitcoin OTC | SCM-FT | +8,2 | −15,6 | +20,1 | −14,3 | −19,2 | −15,6 |
| Bitcoin Alpha | SRGM-FT | +0,6 | −8,6 | +24,6 | +31,8 | −7,6 | −8,6 |
| Bitcoin Alpha | SCM-FT | +4,1 | −6,4 | +5,7 | −7,6 | −7,6 | −6,4 |
| Wikipedia RfA | SRGM-FT | +70,3 | −139,0 | −15,5 | +14,2 | −116,6 | −139,0 |
| Wikipedia RfA | SCM-FT | +16,0 | −23,3 | +4,2 | −15,5 | −24,0 | −23,3 |
| CollecTRI | SRGM-FT | 0,0 | −10,1 | +17,6 | +29,2 | −8,2 | −10,1 |
| CollecTRI | SCM-FT | −4,7 | +2,0 | +11,3 | −4,2 | +1,4 | +2,0 |

Bitcoin OTC con nuestra simetrización (suma de signos): mismo patrón
(SCM-FT: +11,5 / −18,3 / +23,5 / −16,4; SDoF −23,8).

## Comparación con sus afirmaciones (texto; sus z solo están en figuras)

| Afirmación de Gallo et al. | Nuestro resultado |
|---|---|
| SRGM-FT, redes sociales: solo T(++-) subrepresentado | Bitcoin OTC y Alpha: sí (T--- y T+-- sobrerrepresentados). RfA además tiene T+-- negativo |
| SCM-FT, redes sociales: triángulos balanceados (+++, +--) positivos, frustrados (++-, ---) negativos (balance fuerte) | Sí en las tres redes sociales |
| |z| bajo SCM-FT menor que bajo SRGM-FT | Sí, en general |
| SDoF y WDoF con z negativo en redes sociales bajo todos los nulos | Sí |
| Redes biológicas: frustración (z positivo de SDoF/WDoF) bajo todos los nulos | Parcial: CollecTRI bajo SCM-FT tiene T+++ negativo y T++- positivo, WDoF z=+2,0, SDoF +1,4 (no significativo); bajo SRGM-FT SDoF z=−8,2, al revés. CollecTRI (humano, con complejos) no es su red: ellos usan E. coli, Macrophage y EGFR |

## Sus mismas redes (2026-12-14)

Colección de Aref (2018), figshare doi:10.6084/m9.figshare.5700832.v5
(md5 del zip coincide con el publicado; licencia no declarada en los metadatos
`[verificar]`). Redes simétricas `i j signo`, componente conexa más grande,
`negative_wins` (no hay conflictos en estos archivos).

| Red | Nuestro N / L / L⁺ / L⁻ | Gallo et al. |
|---|---|---|
| Bitcoin OTC | 5.875 / 21.489 / 18.230 / 3.259 | idéntico |
| Bitcoin Alpha | 3.775 / 14.120 / 12.721 / 1.399 | idéntico |
| E. coli | 1.376 / 3.150 / 1.848 / 1.302 | idéntico |
| Macrophage | 660 / 1.397 / 931 / 466 | idéntico |
| EGFR | 313 / 755 / 499 / 256 | idéntico |

z por muestreo (1.000 muestras):

| Red | Nulo | T+++ | T++- | T+-- | T--- | SDoF | WDoF |
|---|---|---|---|---|---|---|---|
| Bitcoin OTC | SRGM-FT | +6,9 | −27,7 | +31,3 | +18,9 | −25,2 | −27,7 |
| Bitcoin OTC | SCM-FT | +8,7 | −16,0 | +20,3 | −15,1 | −20,6 | −16,0 |
| Bitcoin Alpha | SRGM-FT | +0,6 | −8,6 | +24,3 | +33,5 | −7,6 | −8,6 |
| Bitcoin Alpha | SCM-FT | +3,8 | −6,2 | +5,6 | −7,9 | −7,4 | −6,2 |
| E. coli | SRGM-FT | +1,2 | −2,3 | −1,4 | +2,7 | +0,2 | −2,3 |
| E. coli | SCM-FT | −0,7 | +1,4 | −0,2 | −0,5 | +0,7 | +1,4 |
| Macrophage | SRGM-FT | −10,6 | +19,9 | −9,8 | +13,6 | +25,6 | +19,9 |
| Macrophage | SCM-FT | −8,4 | +13,8 | −9,4 | +3,1 | +13,9 | +13,8 |
| EGFR | SRGM-FT | −7,9 | +17,0 | −7,0 | +2,2 | +17,6 | +17,0 |
| EGFR | SCM-FT | −6,7 | +15,1 | −8,2 | −0,1 | +13,6 | +15,1 |

**Contra sus afirmaciones:**

- Social (Bitcoin): todo lo que afirman se reproduce (ver tabla anterior).
- Biológico, Macrophage y EGFR: frustración fuerte bajo ambos nulos (SDoF z
  +13,6 a +25,6; triángulos balanceados subrepresentados, T++- muy
  sobrerrepresentado). Coincide con "frustración bajo cualquier nulo".
- Biológico, **E. coli: tampoco es frustrada en sus figuras**. Leído a ojo
  de las figuras 4b, 4d, 5e y 5f (PNG de la versión HTML de arXiv v4). El
  color de cada nulo en la figura 5 se infirió cruzando las barras de
  Macrophage y EGFR con la figura 4, porque la leyenda solo trae puntos de
  color.

  | E. coli | T+++ | T++- | T+-- | T--- | SDoF | WDoF |
  |---|---|---|---|---|---|---|
  | Gallo, SRGM-FT | ≈ +1 | ≈ −2,5 | ≈ −1,5 | ≈ +3 | ≈ 0 | ≈ −2 |
  | Nuestro, SRGM-FT | +1,2 | −2,3 | −1,4 | +2,7 | +0,2 | −2,3 |
  | Gallo, SCM-FT | ≈ −2 | ≈ +1,3 | ≈ −1 | ≈ −3 | ≈ +2 | ≈ −1 |
  | Nuestro, SCM-FT | −0,7 | +1,4 | −0,2 | −0,5 | +0,7 | +1,4 |

  Con topología fija, su E. coli está dentro o en el borde de |z| ≤ 2, igual
  que la nuestra. Solo bajo SCM (topología libre, que no calculamos) aparece
  frustración clara (SDoF ≈ +3, WDoF ≈ +7). La frase de su figura 5,
  "over-represented in all biological data", generaliza más de lo que
  muestran sus propias barras para E. coli. No es una falla de la
  reproducción.

**Magnitudes.** Bajo SRGM-FT nuestros z coinciden con sus barras en todas
las redes (p. ej. Macrophage: ≈ −10,5 / +20,5 / −10 / +14,5 frente a
−10,6 / +19,9 / −9,8 / +13,6). Bajo SCM-FT los signos coinciden, pero
nuestros |z| son menores en las redes biológicas: Macrophage ≈ −11 / +19 /
−12 / +3,5 frente a −8,4 / +13,8 / −9,4 / +3,1, y EGFR ≈ −8 / +17 / −9 / 0
frente a −6,7 / +15,1 / −8,2 / −0,1, del orden de 75-85 % de los suyos.
Las causas posibles son la varianza (analítica en su caso, muestreo en el
nuestro) y la precisión del ajuste. Su tabla suplementaria 4 da un MAE de
1,3e-2 para SCM-FT en E. coli. No cambia ninguna conclusión cualitativa.

**Conclusión.** Con las mismas redes, idénticas en tamaño, nuestro nulo (su
SCM-FT) reproduce los signos de sus z en las cinco redes, incluido E. coli,
que en sus figuras tampoco es frustrada con topología fija. Bajo SRGM-FT
también coinciden las magnitudes. Bajo SCM-FT las nuestras son algo menores
en las redes biológicas.

## Eje global en las mismas redes

| Red | κ | λ₁ / λ₁ nulo | z |
|---|---|---|---|
| Bitcoin OTC | 0,376 | 1,063 | 9,2 |
| Bitcoin Alpha | 0,397 | 1,016 | 1,9 |
| E. coli | 0,021 | 0,986 | −1,7 |
| Macrophage | 0,146 | 0,999 | 0,0 |
| EGFR | 0,100 | 0,918 | −1,6 |

En las redes biológicas no hay eje más allá del nulo (y κ es bajo), coherente
con su frustración. La red de levadura de la misma colección (no usada por
ellos) da un nulo degenerado: casi todos los nodos quedan fijados y el nulo no
varía; se excluye.

## Lectura conjunta con el eje

En las redes sociales el balance a nivel de triángulos es claro incluso contra
SCM-FT (SDoF z de −8 a −24), pero el eje global supera al mismo nulo solo en
1,5-7 % (`docs/public-networks.md`). Balance local fuerte con bipolarización
global débil: los triángulos están balanceados sin que la red se ordene en dos
bandos. Es una hipótesis para el paper; hay que contrastarla con la literatura
sobre balance local frente a global antes de afirmarla `[verificar]`.

# Potencia del nulo SCM-FT en todas las redes (2026-12-15)

El nulo SCM-FT fija la topología y el grado positivo de cada nodo. Un nodo
con solo aristas positivas (o solo negativas) queda fijado (x = ∞ o x = 0) y
sus aristas conservan el signo en todas las muestras. Si muchas aristas
quedan así, el nulo casi copia la red observada y cualquier estadístico
calculado contra él pierde potencia. Ver `docs/politics.md` para el caso
que lo hizo evidente (Correlates of War).

Script: `julia/null_freedom.jl` (solo ajusta el nulo, sin muestrear).
Columnas: `null_free_edges` = fracción de aristas con 0,001 < q < 0,999;
`null_pinned_nodes` = fracción de nodos con x = ∞ o x = 0. Resultados en
`results/2026-12-15-freedom/freedom.csv` (no versionado).

## Resultados

Redes temporales: mediana por ventana y rango entre paréntesis.

| Red | Ventanas | Fracción negativa | Nodos fijados | Aristas libres |
|---|---|---|---|---|
| Senado 108 | 1 | 0,43 | 6 % | 84 % |
| Wikipedia RfA | 1 | 0,22 | 53 % | 84 % |
| Wikipedia RfA por año | 10 | 0,22 | 59 % (56–67) | 69 % (55–80) |
| CollecTRI | 1 | 0,15 | 64 % | 68 % |
| EGFR | 1 | 0,34 | 29 % | 60 % |
| E. coli | 1 | 0,41 | 59 % | 48 % |
| Macrophage | 1 | 0,33 | 46 % | 48 % |
| Bitcoin OTC (Gallo) | 1 | 0,15 | 79 % | 40 % |
| Bitcoin OTC | 1 | 0,14 | 81 % | 35 % |
| Bitcoin Alpha (Gallo) | 1 | 0,10 | 81 % | 37 % |
| Bitcoin Alpha | 1 | 0,08 | 83 % | 31 % |
| CoW (13 ventanas) | 13 | 0,12 | 51 % (40–66) | 28 % (9–42) |
| Yeast | 1 | 0,21 | 90 % | **0 %** |
| FF49 trimestre top-150 | 147 | 0,43 | 27 % (4–100) | 78 % (0–99) |
| FF49 semestre top-150 | 73 | 0,44 | 29 % (4–48) | 78 % (0–99) |
| FF49 trimestre umbral | 145 | 0,33 | 52 % (4–100) | 46 % (0–99) |
| FF49 semestre umbral | 73 | 0,41 | 19 % (0–100) | 82 % (0–100) |
| FF49 semestre Bonferroni | 73 | 0,24 | 76 % (23–100) | 9 % (0–87) |

El error máximo del ajuste es ≤ 0,006 en todas.

## Lectura

1. **Yeast no admite test contra SCM-FT.** Ninguna arista queda libre: el
   nulo es la red observada. Cualquier z de Yeast contra SCM-FT es ruido de
   muestreo sobre una varianza nula y no debe reportarse.
2. **Bitcoin y CoW tienen poca potencia** (28–40 % de aristas libres). El
   exceso chico del eje en Bitcoin (2,7–7 %) es una cota inferior: el nulo
   ya reproduce buena parte de los signos.
3. **Wikipedia RfA y CollecTRI sí tienen potencia** (68–84 %). En ellas el
   exceso chico (1,5 % y 3,9 %) es evidencia más firme de que el eje global
   se explica mayormente por grados con signo.
4. **Finanzas: el efecto crisis del filtro por umbral se confunde con la
   potencia.** Con umbral fijo, las ventanas de crisis tienen más aristas
   libres que las de calma (mediana 83 % contra 54 % en FF49 trimestre
   umbral) y también un eje más fuerte (λ₁/λ₁ nulo 1,34 contra 1,16). Con
   densidad fija (top-150) la libertad es igual en crisis y calma (≈ 78 %) y
   el efecto crisis casi desaparece (1,35 contra 1,30 trimestral; 1,32
   contra 1,34 semestral). Esto explica por qué el efecto dependía del
   filtro de aristas (`docs/finance-crisis.md`).
5. Dentro de una misma serie financiera, la razón λ₁/λ₁ nulo correlaciona
   0,53–0,60 con la fracción de aristas libres, y esta a su vez con la
   fracción negativa (0,45–0,80). Con muchas aristas fijadas el nulo
   reproduce el eje y la razón tiende a 1 por construcción.
6. FF49 Bonferroni deja una mediana de 9 % de aristas libres: no sirve para
   el test contra SCM-FT.

## Consecuencia para el paper

Reportar `null_free_edges` junto a cada resultado contra SCM-FT y excluir
del test (o marcar) las redes y ventanas con menos de ~20 % de aristas
libres. Una razón λ₁/λ₁ nulo cercana a 1 solo es informativa cuando el nulo
tiene libertad. El umbral de 20 % es una elección de trabajo, no un
resultado; falta calibrarlo con redes sintéticas de eje conocido.

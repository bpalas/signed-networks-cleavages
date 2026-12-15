# Finanzas: crisis frente a calma (2026-12-14)

Redes FF49 por semestre, 1990-2026, sin modo de mercado (`configs/finance_ff49.yaml`),
filtro FDR (q=0,05) y Bonferroni (α=0,01). Semestres con al menos 20 aristas.
Lote `results/2026-12-14-finance-crisis` (`axis_roles`, `null_reps=500`,
`null_lambda_reps=500`).

**Definición fijada antes de mirar resultados.** Crisis: semestres que se cruzan
con recesiones NBER (1990-07 a 1991-03, 2001-03 a 2001-11, 2007-12 a 2009-06,
2020-02 a 2020-04). Estrés (aparte): 1998 LTCM, 2002 baja bursátil, 2011
eurozona, 2022. Calma: el resto. FDR: 9 crisis, 5 estrés, 57 calma; Bonferroni:
7, 5, 41.

## Resultados

| Red | Métrica | Crisis (mediana) | Calma (mediana) | Mann-Whitney p | Coef. crisis con controles (t) |
|---|---|---|---|---|---|
| FDR | z de λ₁ contra nulo | 6,94 | 5,77 | 0,60 | +1,07 (0,96) |
| FDR | λ₁ / λ₁ nulo | 1,38 | 1,30 | 0,56 | — |
| FDR | κ | 0,38 | 0,48 | 0,45 | −0,13 (−2,38) |
| FDR | fracción negativa | 0,41 | 0,40 | 0,82 | 0,00 (−0,11) |
| Bonferroni | z de λ₁ | 2,30 | 2,73 | 0,81 | +1,56 (1,30) |
| Bonferroni | λ₁ / λ₁ nulo | 1,16 | 1,13 | 0,46 | — |
| Bonferroni | κ | 0,42 | 0,46 | 0,76 | −0,08 (−1,28) |

Controles de la regresión: estrés, año y log(aristas). κ ponderado da lo mismo
(FDR t=−2,46; Bonferroni t=−1,45).

## Lectura

1. **No hay diferencia robusta entre crisis y calma** con la definición fijada.
   Ninguna prueba no paramétrica es significativa. El único efecto con
   controles (κ menor en crisis, t≈−2,4 en FDR) no aparece con Bonferroni y no
   sobrevive a corregir por las ~10 pruebas.
2. **El eje sí existe casi siempre.** En FDR el 83 % de los semestres tiene z de
   λ₁ > 3 contra el nulo de máxima entropía: hay más polarización de la que
   explican los grados positivos. Bonferroni: 35 %.
3. **El z depende del tamaño** (Spearman con n_aristas 0,51 en FDR), así que no
   se compara bien entre periodos. El cociente λ₁/λ₁ nulo depende menos (0,16)
   y tampoco separa crisis de calma.
4. 2008 (z 16 y 13) y 2020-H1 (13,5) tienen los z más altos de la serie, pero
   1990-91 y 2009-H1 no: los choques de 2008 y 2020 destacan, las recesiones como
   categoría no.

## Límites

- Pocas crisis (7-9 semestres) y semestres autocorrelacionados: poca potencia.
- En redes chicas con muchos nodos fijados el nulo casi no varía y el z sale
  degenerado (±1,0 exacto en varios semestres).
- El semestre es una ventana gruesa: un choque de dos meses (2020) se diluye.

## Ventanas trimestrales y densidad fija (2026-12-14)

Redes nuevas (`configs/finance_ff49.yaml`): trimestre con FDR
(`ff49-quarter-1990-2026`, 147 trimestres) y densidad fija con las 150 aristas
de mayor |r| por ventana (`ff49-quarter-top150`, `ff49-semester-top150`); con
densidad fija el tamaño deja de confundir. Lote
`results/2026-12-14-finance-short`. Misma definición de crisis (NBER) y estrés.

| Red | Métrica | Crisis | Calma | Mann-Whitney p | Coef. con controles (t) |
|---|---|---|---|---|---|
| Trimestre FDR | λ₁ / λ₁ nulo | 1,34 | 1,16 | 0,016 | +0,19 (2,68) |
| Trimestre FDR | z de λ₁ | 5,87 | 3,57 | 0,014 | +2,47 (1,03) |
| Trimestre FDR | fracción negativa | 0,44 | 0,34 | 0,048 | +0,06 (1,90) |
| Trimestre FDR | κ | 0,53 | 0,41 | 0,51 | −0,07 (−1,64) |
| Trimestre top-150 | λ₁ / λ₁ nulo | 1,35 | 1,30 | 0,30 | +0,08 (1,41) |
| Trimestre top-150 | κ | 0,41 | 0,38 | 0,74 | +0,02 (0,49) |
| Semestre top-150 | λ₁ / λ₁ nulo | 1,32 | 1,36 | 0,74 | +0,03 (0,41) |
| Semestre top-150 | κ | 0,40 | 0,43 | 0,59 | −0,03 (−0,52) |

Crisis/estrés/calma: trimestre FDR 13/9/94; trimestre top-150 16/10/121;
semestre top-150 9/5/59.

### Lectura

1. **Con trimestres y filtro FDR aparece un efecto**: en crisis el eje es más
   fuerte que lo que explica el nulo (λ₁/λ₁ nulo 1,34 frente a 1,16; t=2,7 con
   año, estrés y log(aristas) como controles) y hay más aristas negativas.
2. **Con densidad fija el efecto desaparece** (trimestre y semestre). El efecto
   FDR depende entonces de cuántas correlaciones pasan el filtro en crisis, no
   solo de cómo se ordenan los signos. No hay evidencia robusta de que las
   crisis polaricen más la red residual de industrias.
3. **El z de λ₁ no sirve para comparar periodos.** 2025-T3 tiene z=79 (FDR) y 42
   (top-150) con un cociente λ₁/λ₁ nulo de 1,19 (normal): muchos nodos tienen
   todas sus aristas de un signo, el nulo los fija y su varianza colapsa. Usar
   el cociente como medida de intensidad.
4. 2008 sigue siendo el periodo más polarizado en todas las variantes.

## Potencia del nulo (2026-12-15)

Con filtro por umbral, las ventanas de crisis dejan más aristas libres en el
nulo que las de calma (83 % contra 54 %): el efecto crisis se confunde con
la potencia del test.
Con densidad fija la libertad es igual en ambos regímenes y el efecto crisis
desaparece. Detalle en `docs/null-power.md`.

## Siguiente

- Reportar el cociente λ₁/λ₁ nulo (o un percentil) y no el z.
- Ventanas móviles y control de autocorrelación (bloques o permutación de
  etiquetas de crisis por bloques) antes de cualquier afirmación.
- El resultado no es aún publicable como hallazgo de crisis; sí sirve como
  ejemplo de que el filtro de aristas puede fabricar o borrar el efecto.

# Calibración de potencia y número de ejes (2026-12-15)

## Calibración del umbral de aristas libres

Script: `julia/power_calibration.jl`. 1.280 redes Chung-Lu (n = 400, grados
Pareto 2,5) con dos bandos plantados: cada arista lleva el signo s_i s_j con
probabilidad β y, si no, un signo al azar negativo con probabilidad 0,03–0,5.
Grado medio 4–32; bandos de 50/50 u 85/15; 10 réplicas por celda; 100
muestras del nulo SCM-FT. Detección: z de λ₁ > 2. Resultados en
`results/2026-12-15-power/grid.csv` (no versionado).

Fracción detectada según aristas libres y fuerza del eje:

| Aristas libres | β = 0 | β = 0,3 | β = 0,5 | β = 0,7 |
|---|---|---|---|---|
| < 40 % | 0,00 | 0,00 | 0,00–0,09 | 0,08–0,17 |
| 40–60 % | 0,00 | 0,02 | 0,04 | 0,41 |
| 60–80 % | 0,02 | 0,00 | 0,02 | 0,49 |
| > 80 % | 0,00 | 0,08 | 0,56 | 0,97 |

Lectura:

1. **Falsos positivos ≈ 0–2 %**: el test es conservador. Con β = 0 la
   razón λ₁/λ₁ nulo tiene mediana 0,98–0,99, no 1: el nulo infla un poco
   λ₁. Una razón observada de 1,00 ya es levemente mayor que lo esperado.
2. **Bajo 40 % de aristas libres el test casi no detecta nada**, ni siquiera
   con β = 0,7 (un eje fuerte). Entre 40 y 80 % detecta la mitad de los ejes
   fuertes. Solo sobre 80 % la potencia es alta.
3. Las aristas libres y el grado medio van juntos (grado bajo deja más
   nodos fijados), así que la tabla mezcla ambos efectos. Para clasificar una
   red basta la fracción de aristas libres, que es lo que se observa.

**Regla propuesta** para la clase de cada red:

- < 40 % de aristas libres: **indeterminada** (no se puede afirmar ausencia).
- 40–80 %: potencia baja; un resultado negativo es débil.
- > 80 %: un resultado negativo es informativo.

Con esta regla, Yeast, Bitcoin, CoW y FF49 Bonferroni son indeterminadas;
E. coli, EGFR, Macrophage y CollecTRI son de potencia baja; el Senado y
Wikipedia RfA son informativas (`docs/null-power.md`).

## Número de ejes (k grupos)

Script: `julia/axis_count.jl`. Compara los 8 mayores valores propios de A
con el percentil 95 del valor propio de la misma posición en 50 muestras
del nulo; el número de ejes es la cantidad de posiciones iniciales que lo
superan (grupos ≈ ejes + 1).

| Red | Aristas libres | Ejes | λ₁ obs / q95 nulo | λ₂ obs / q95 nulo |
|---|---|---|---|---|
| Senado | 84 % | 2 | 45,2 / 32,9 | 29,5 / 18,6 |
| Wikipedia RfA | 84 % | ≥ 8 | 118,6 / 117,5 | 93,7 / 90,5 |
| Bitcoin OTC | 40 % | ≥ 8 | 46,8 / 44,4 | 29,2 / 27,7 |
| Bitcoin Alpha | 37 % | 5 | 40,9 / 40,6 | 24,7 / 23,8 |
| CollecTRI | 68 % | 5 | 130,6 / 126,2 | 89,1 / 76,4 |
| E. coli, EGFR, Macrophage | 48–60 % | 0 | — | — |
| Yeast | 0 % | 0 | idéntico al nulo | — |
| CoW (13 ventanas) | 9–42 % | 0 en todas | — | — |
| FF49 semestre top-150 (73) | — | 1 o 2 en 60 de 73 | — | — |

Lectura:

1. **El Senado tiene un segundo eje fuerte** (λ₂ 59 % sobre el nulo, más
   que el primero). Sugiere tres grupos y no dos; sin la afiliación
   partidaria no se puede decir cuáles.
2. **En las redes grandes el conteo no sirve tal cual.** Wikipedia RfA y
   Bitcoin superan al nulo en todas las posiciones, pero por 1–5 %: con
   miles de nodos la varianza del nulo es tan chica que cualquier exceso es
   significativo. Hace falta exigir además un tamaño de efecto (por ejemplo,
   λ_k obs / q95 > 1,1) o controlar la localización en hubs.
3. FF49 tiene uno o dos ejes en la mayoría de los semestres.

## Pendiente

- Fijar el umbral de tamaño de efecto para el conteo de ejes y repetirlo.
- Calibrar el conteo con redes de k = 3 y 4 bandos plantados.

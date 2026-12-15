# Finanzas: qué separa el eje (2026-12-15)

Red `ff49-semester-top150` (49 industrias de Kenneth French, 73 semestres
1990-2026, sin modo de mercado, 150 aristas por semestre). Script
`julia/axis_sides.jl`: vector propio principal de A por semestre, con el signo
de cada semestre alineado a la suma de los anteriores (el signo de un vector
propio es arbitrario). Resultados en `results/2026-12-15-ff49-sides/`
(no versionado).

## Lados

Columnas: `share_positive` = fracción de semestres en el lado positivo;
`mean_u` = componente media en el eje.

| Lado | Industrias (share_positive) |
|---|---|
| Positivo, estable | Food 0,92 · Beer 0,93 · Hshld 0,93 · Drugs 0,94 · Smoke 0,92 · MedEq 0,88 · Soda 0,87 · Util 0,85 · Insur 0,81 · Banks 0,81 · Meals 0,81 · Telcm 0,80 · Rtail 0,78 |
| Negativo, estable | Steel 0,16 · Mach 0,19 · FabPr 0,20 · Mines 0,26 · Coal 0,27 · Gold 0,35 · Oil 0,42 |
| Sin lado fijo (≈0,5) | Chips 0,49 · Hardw 0,50 · Softw 0,55 · Autos 0,47 · ElcEq 0,52 · Cnstr 0,45 · RlEst 0,61 |

**Lectura.** Con el modo de mercado removido, el eje separa industrias
**defensivas** (consumo básico, salud, servicios básicos, seguros) de
industrias **cíclicas y de materias primas** (acero, maquinaria, minería,
carbón, petróleo). Es la división defensivo/cíclico conocida en finanzas
`[verificar referencia]`, así que el clivaje financiero es interpretable y no
un artefacto del filtro. Tecnología, autos y construcción cambian de lado
entre periodos: no pertenecen de forma estable a ninguno de los dos bandos.

## Persistencia

En promedio, una industria conserva su lado entre semestres consecutivos en
72 % de los casos. Falta el nulo de persistencia (permutar signos dentro de
cada semestre y repetir la alineación) para saber cuánto de ese 72 % se
espera por azar; en la tesis el valor comparable fue 83 % contra 56 % del
nulo.

## Pendiente

- Nulo de persistencia.
- Ver si tecnología cambia de lado por épocas (antes y después de 2000) o
  sin patrón.

# Nulo factorial para redes de correlación (2026-12-15)

## Pregunta

¿El eje de FF49 (defensivas frente a cíclicas) es una oposición real entre
industrias, o un artefacto de construir la red quitando el modo de mercado?
Si varios sectores solo co-varían positivamente, al proyectar fuera el factor
común las correlaciones residuales entre sectores quedan negativas, y la red
signada puede mostrar un eje sin que exista antagonismo en los datos.

## Nulo

`python/signed_roles/correlation_null.py`, `scripts/build_correlation_null.py`.
Por cada semestre:

1. Correlación de los retornos crudos (antes de quitar el mercado).
2. Número de factores k: autovalores sobre el borde de Marchenko-Pastur
   (mediana k = 2).
3. Dos modelos de k factores:
   - **no negativo**: cargas ≥ 0 (NMF simétrica de la parte positiva). Hay
     sectores, pero ninguna oposición.
   - **signo libre**: los k componentes principales. Es la calibración y
     permite oposición.
4. 20 réplicas de retornos gaussianos con la misma duración del semestre,
   pasadas por el **mismo pipeline** de la red observada: quitar el mercado,
   filtrar aristas y tomar el signo.
5. Conteo de ejes (`julia/axis_count.jl`, nulo SCM, umbral 1,05) en las redes
   observadas y en las nulas.

Ajuste a las correlaciones crudas: error medio por par de 0,021 (no negativo)
y 0,020 (signo libre). Las correlaciones de FF49 se describen igual de bien sin
oposición.

## Resultados

Solo cuentan las ventanas informativas, con más de 40 % de aristas libres
tanto en la red observada como en al menos 10 réplicas nulas.

| Filtro de aristas | Nulo | Ventanas | Eje observado | Eje nulo | λ₁/SCM observado | λ₁/SCM nulo | Observado > q95 nulo |
|---|---|---|---|---|---|---|---|
| FDR 5 % | no negativo | 36 | 92 % | 100 % | 1,35 | 1,80 | 1 de 36 |
| FDR 5 % | signo libre | 42 | 93 % | 100 % | 1,34 | 1,91 | 1 de 42 |
| top-150 (densidad fija) | no negativo | 69 | 97 % | 89 % | 1,35 | 1,66 | 26 de 69 |
| top-150 (densidad fija) | signo libre | 69 | 97 % | 88 % | 1,35 | 1,64 | 27 de 69 |

Resultados en `results/2026-12-15-correlation-null*/` (no versionado).

## Lectura

- **El eje de FF49 no requiere antagonismo.** Un modelo con sectores que solo
  co-varían positivamente, pasado por el mismo pipeline, produce un eje en
  89–100 % de las réplicas, con λ₁/SCM mayor que el observado.
- Los modelos con y sin oposición dan resultados indistinguibles en todas las
  métricas. Si la oposición entre industrias fuera la causa del eje, el modelo
  de signo libre debería reproducir el observado mejor que el no negativo, y no
  lo hace.
- Con densidad fija el observado supera al nulo en unas 26 de 69 ventanas, pero
  lo hace por igual contra los dos modelos. Eso es desajuste del modelo de k
  factores (se pierden factores débiles), no evidencia de oposición.
- **Conclusión:** FF49 no es un ejemplo de clivaje no político. El eje lo
  fabrica la remoción del modo de mercado sobre una estructura sectorial
  positiva. La lectura "defensivas frente a cíclicas" describe los dos
  sectores más grandes que quedan, no un conflicto.

## Alcance y cautelas

- Vale para redes de correlación construidas quitando un factor común. Las
  redes craneales no quitan ningún factor y tienen correlaciones negativas
  crudas, así que este nulo no las juzga. Falta el tamaño muestral de la fuente
  para simular `[verificar]`.
- Los modelos factoriales son gaussianos y estacionarios dentro del semestre.
- k por Marchenko-Pastur subestima factores débiles; un k mayor mejoraría la
  calibración sin cambiar la comparación entre los modelos.
- Consecuencia metodológica para el paper: **toda red de correlación necesita
  un nulo de su propia construcción**, además del nulo de grados con signo. El
  SCM por sí solo declara eje en FF49.

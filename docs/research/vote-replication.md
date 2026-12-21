# ¿La alineación entre temas depende de una sola capa?

En dos fuentes de votos registrados, los ejes temáticos están más alineados de lo que
se esperaría si las identidades fueran intercambiables entre capas. En ambas baja
la dimensión efectiva D, donde 1 indica ejes coincidentes y 6 indica seis ejes
ortogonales. **El cambio temporal sigue siendo incierto**.

## Qué cambia al quitar un tema

Con los mismos actores, al retirar las resoluciones sobre el conflicto palestino
(`me`, 108 y 89 votaciones), la variación regularizada de la ONU pasa de −0,262
a +0,105. La estándar pasa de −0,339 a +0,154. Es el único tema que invierte
el signo. En la Corte las seis omisiones mantienen la caída regularizada
(entre −0,146 y −0,085). [Resultados por omisión](vote-influence.csv).

La comparación es descriptiva y se eligió tras observar los datos. Quitar un tema
también cambia el máximo de D. Comparamos la dirección del cambio dentro de cada
conjunto fijo de temas. El resultado sugiere investigar si una capa inicialmente
transversal se acerca al resto. Para contrastarlo se podría fijar el eje de los otros
cinco temas y medir cuánto predice los votos reservados del sexto en otros años,
frente a un modelo que conserve las propensiones de voto por actor y resolución.

## Paneles

- [ONU, Voeten vía TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/619e19f7ee7a80213cae23153f86b53206959f92/data/2021/2021-03-23).
  157 países, 396 votaciones en 2000–09 y 367 en 2010–19. Se usaron
  decisiones de un solo tema, votos sí y no, con abstenciones y ausencias
  sin puntuar. Colonialismo, desarme, desarrollo económico, derechos humanos,
  conflicto palestino y armas nucleares.
- [Supreme Court Database 2015_03, copia archivada](https://github.com/mjbommar/scotus-predict-v2/tree/e34e372efb6e20a3d35799ac4013540ee00d5380/data/input).
  Los mismos nueve jueces, 222 sentencias en los términos 1995–99 y 193 en
  2000–04. Mayoría y disidencia, primer expediente por caso. Derechos civiles,
  procedimiento penal, actividad económica, federalismo, Primera Enmienda y poder judicial.

Se retienen asuntos con al menos 15 decisiones divididas por período y actores
con voto válido en al menos la mitad de cada combinación tema-período.
Se descartan las decisiones que quedan unánimes en ese panel. Cada voto ±1
se centra entre participantes de la decisión. Las ausencias aportan residuo cero.
La red suma productos de residuos por par y elimina la diagonal. Esto pondera
más el acuerdo de una minoría que el de una mayoría amplia.

Por capa se obtiene el vector propio principal de S A S, con S diagonal de
entradas (grado absoluto + τ) elevado a −1/2. Se multiplica por S, se centra y
se normaliza a longitud uno. τ vale cero o el grado absoluto medio. Si Q es el
promedio de los productos exteriores de estos vectores, D = 1 / tr(Q²).
La orientación arbitraria del eje no cambia D.

## Contrastes exploratorios

| Fuente | Estimador | D inicial | D final | p por voto | q por voto | p por año | q por año |
|---|---|---:|---:|---:|---:|---:|---:|
| ONU | Estándar | 2,044 | 1,705 | 0,620 | 0,620 | 0,859 | 0,900 |
| ONU | Regularizado | 1,935 | 1,674 | 0,580 | 0,620 | 0,900 | 0,900 |
| Corte | Estándar | 1,199 | 1,014 | 0,076 | 0,168 | 0,071 | 0,286 |
| Corte | Regularizado | 1,157 | 1,027 | 0,084 | 0,168 | 0,183 | 0,365 |

- Alineación en cada período. Se permutaron identidades de forma independiente
  por tema, manteniendo la misma permutación en ambos períodos. En las ocho
  comparaciones de seis temas, p unilateral = 0,001 (999 permutaciones, sin
  corrección). Este contraste rompe también las propensiones individuales.
- Cambio por voto. Se reasignaron 999 veces decisiones completas dentro de cada
  tema manteniendo los tamaños de las ventanas. Se recalcularon los ejes.
  El p bilateral duplica la menor cola, con corrección de una réplica.
- Cambio por año. Se comparó el valor absoluto del cambio al reasignar años
  completos simultáneamente para todos los temas. En la ONU se sortearon 999
  particiones y se incluyó la observada. En la Corte se enumeraron las 126
  particiones distintas salvo intercambio de las dos mitades. Este control
  conserva dependencias dentro del año y supone años intercambiables.
- Los valores q usan Benjamini–Hochberg sobre cuatro comparaciones por tipo
  de contraste temporal. Las 80 combinaciones de terna y estimador se ajustan
  aparte para el contraste por voto. [Tabla completa](vote-replication.csv).

Este piloto replica la medida de alineación. Los contrastes temporales evalúan
intercambiabilidad y difieren del [modelo de eje persistente de Chile](temporal-null.md).
Las etiquetas temáticas siguen dependiendo de la codificación de cada fuente.
Dos ventanas permiten comparar niveles, pero no fechar la aparición de un clivaje
ni evaluar la calidad de las extracciones chilenas.

## Reproducción

Desde la raíz con el paquete instalado, las fuentes se descargan en
`data/raw/vote_layers` desde revisiones fijas. Las semillas están en el código.

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.vote_replication > docs/research/vote-replication.csv
OPENBLAS_NUM_THREADS=1 python -m scripts.vote_influence > docs/research/vote-influence.csv
```

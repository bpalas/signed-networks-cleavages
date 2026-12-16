# Perfil del clivaje: más allá de "hay eje / no hay eje" (2026-12-16)

## Pregunta

El conteo de ejes (`julia/axis_count.jl`) dice si el primer autovalor supera al
nulo, pero no qué forma tiene el conflicto. ¿Se pueden distinguir tipos de
clivaje entre redes?

## Descriptores

`julia/cleavage_profile.jl` toma el autovector principal u1 de A, parte los
nodos por signo de u1 y calcula, en la red observada y en 20 muestras del nulo
SCM-FT (5 si n > 20.000), con la partición recalculada en cada muestra:

| Descriptor | Definición | Lectura |
|---|---|---|
| Simetría (`balance`) | 2·min(masa de u1² en cada lado) | 1: dos bandos de igual peso; 0: un grupo contra nada |
| Extensión (`coverage`) | (1/Σu1⁴)/n | fracción de nodos que efectivamente cargan en el eje |
| Antagonismo (`neg_across`) | fracción de aristas negativas que cruzan la partición | conflicto entre bandos |
| Cohesión (`pos_within`) | fracción de aristas positivas dentro de un lado | apoyo dentro de bandos |
| Frustración | (negativas dentro + positivas a través)/m | cuánto explica la partición los signos |
| Concentración en hubs (`hub_corr`) | Spearman(\|u1\|, grado) | eje llevado por nodos de alto grado |

Se reporta cada descriptor contra el nulo: exceso = observado − media nula, y z.
El nulo también optimiza su propia partición, así que el exceso no es un sesgo
de selección.

`scripts/analyze_profile.py` resume por red (mediana sobre periodos).
Resultados en `results/2026-12-16-profile/`.

## Resultados

Redes con eje (exceso sobre el nulo):

| Red | Simetría obs (nulo) | Extensión obs (nulo) | Antagonismo ex. | Cohesión ex. | Frustración z |
|---|---|---|---|---|---|
| Senado, votaciones (periodos con eje) | 0,75 (0,01) | 0,85 (0,61) | +0,56 | 0,00 | −25,5 |
| Senado 108 | 0,62 (0,08) | 0,63 (0,46) | +0,40 | −0,05 | −16,0 |
| Senado, copatrocinio | 0,87 (0,62) | 0,59 (0,48) | +0,17 | +0,15 | −23,4 |
| Partidos eslovenos | 0,88 (0,75) | 0,96 (0,64) | +0,24 | +0,26 | −7,1 |
| Sampson | 0,88 (0,54) | 0,59 (0,51) | +0,10 | 0,00 | −3,4 |
| New Guinea | 0,88 (0,66) | 0,68 (0,54) | +0,03 | +0,26 | −5,9 |
| Convote | 0,95 (0,11) | 0,18 (0,10) | +0,38 | +0,06 | −5,3 |
| Cranium (machos, hembras) | 0,11 (0,01–0,02) | 0,73–0,80 (igual) | +0,23 a +0,42 | −0,04 a −0,13 | −2,3 a −1,4 |
| Flying teams | 0,45 (0,25) | 0,33 (0,42) | +0,09 | −0,07 | +0,2 |

Hallazgos:

1. **La simetría es el marcador más limpio de un clivaje real.** En el nulo, el
   autovector principal es casi siempre de un solo lado (simetría 0,01–0,1 en
   redes grandes y en el Senado). En los periodos del Senado con eje la
   simetría mediana es 0,75; en los periodos sin eje es 0,00. Un clivaje es,
   ante todo, dos bandos de peso comparable, y eso es lo que el nulo no produce.

2. **Hay al menos cuatro formas de clivaje:**
   - **Polarización por antagonismo:** votaciones del Senado, Senado 108,
     Sampson. Las negativas caen entre bandos muy por sobre el nulo; la
     cohesión interna no aporta.
   - **Polarización por cohesión:** New Guinea. Los bandos se definen por
     alianzas internas más que por hostilidad cruzada.
   - **Mixta:** copatrocinio y partidos eslovenos, con ambos mecanismos.
   - **Clivaje de élite localizado:** Convote. Dos bandos simétricos, pero
     concentrados en pocos nodos (extensión 0,18) y de alto grado
     (`hub_corr` 0,75).

3. **Dos "ejes" no son clivajes:**
   - **Cranium:** simetría 0,11. Es un grupo chico antagonista contra el
     resto, con una reducción de frustración marginal (z ≈ −2). Es un eje de
     minoría, no dos bandos.
   - **Flying teams:** el autovalor supera al nulo, pero la partición por
     signo no reduce la frustración (z = +0,2). Con cuatro ejes, el conflicto
     es multipolar y una bipartición no lo captura.

4. **Redes grandes: el método espectral no ve nada, ni en el nulo.** En
   Epinions, Slashdot, Wikipedia, Reddit y OmniPath, la extensión observada
   es 0,001–0,01 e idéntica a la del nulo. El autovector se localiza en un
   puñado de nodos densos, un fenómeno conocido en grafos dispersos y
   heterogéneos. Por eso, "no hay eje" en esas redes significa que el operador
   A no puede ver un eje, no que la red no lo tenga. Los subgrafos BFS
   (`docs/subgraphs.md`) ya mostraban lo mismo en tamaños de 25 a 3.200, pero
   con el mismo operador.

5. **FF49 vuelve a mostrar el problema del nulo:** contra SCM-FT, su perfil
   parece polarizado (simetría 0,43–0,64 frente a 0,21–0,32 en el nulo,
   frustración z −3 a −5). Contra el nulo factorial ese eje es un artefacto
   (`docs/correlation-null.md`). El perfil no reemplaza al nulo adecuado.

## Debilidades

- La partición es por signo de u1. Con tres o más grupos (flying teams) no
  basta; falta el perfil sobre k ejes.
- La localización en redes grandes invalida la comparación entre dominios
  hecha con A. El paso siguiente obligado es repetir el conteo de ejes y el
  perfil con un operador regularizado (Bethe Hessian, ya en
  `SignedRoles/bethe.jl`, o A normalizada), antes de afirmar que el clivaje es
  raro en redes en línea.
- `hub_corr` es alta en casi todas las redes, con y sin eje. No discrimina
  por sí sola.

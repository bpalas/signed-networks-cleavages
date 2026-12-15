# Redes políticas: Senado de EE.UU. y Correlates of War

Datos: colección de Aref (2018), figshare doi:10.6084/m9.figshare.5700832.v5,
el mismo zip de `docs/validation-gallo.md`.

- **Senado 108** (`senate-108`): `Senate108th.graphml`, 100 senadores. Las
  aristas son positivas o negativas según el acuerdo en votaciones.
- **Correlates of War** (`cow-sliding`, `cow-gallo`): `Cow.net` (Pajek), 51
  ventanas deslizantes de 4 años, de 1946-49 a 1996-99. La relación es
  alianza (+) o conflicto (−) entre países. `cow-gallo` toma las 13 ventanas
  sin traslape que usan Gallo et al. (`year_stride: 4`).

Script: `julia/signed_profile.jl`. Calcula, por periodo, κ, λ₁ frente a los
nulos SRGM-FT y SCM-FT (200 muestras) y los z de triángulos (1.000
muestras). Resultados en `results/2026-12-15-politics/` (no versionado).

## Tamaños frente a Gallo et al. (tablas suplementarias 2 y 4)

- **Senado:** 100 / 2.461 / 1.414 / 1.047, idéntico.
- **CoW:** 9 de 13 ventanas son idénticas. Las otras cuatro (1946-49,
  1958-61, 1982-85, 1990-97) tienen 1 a 7 nodos más y 1 a 4 aristas más que
  en su tabla, probablemente díadas aisladas que ellos descartan.

## Triángulos

Los z coinciden con sus figuras 3b, 3d (CoW), 4b y 4d (Senado), leídos a
ojo, con diferencias de ±0,5.

| Red | Nulo | T+++ | T++- | T+-- | T--- | SDoF |
|---|---|---|---|---|---|---|
| Senado | SRGM-FT | +22,0 | −61,0 | +11,5 | +0,7 | −107,4 |
| Senado | SCM-FT | +12,0 | −39,0 | +39,4 | −12,6 | −41,3 |
| CoW (13 ventanas) | SRGM-FT | +5,5 a +9,0 | −6,8 a −12,4 | −4,1 a −0,3 | +0,1 a +5,6 | −6,5 a −11,6 |
| CoW (13 ventanas) | SCM-FT | +0,6 a +2,5 | −0,6 a −3,6 | −1,5 a +2,9 | −0,4 a −2,7 | −0,6 a −4,0 |

En CoW, el balance que se ve contra SRGM-FT casi desaparece contra SCM-FT.
Solo 1958-61 tiene |z| > 3. Es lo mismo que muestra su figura 3b.

## Eje global contra el nulo

| Red | κ | λ₁ / λ₁ SCM-FT | z | λ₁ / λ₁ SRGM-FT |
|---|---|---|---|---|
| Senado | 0,348 | 1,416 | 28,3 | 3,163 |
| CoW (13 ventanas) | 0,18–0,43 | 0,989–1,007 | −0,6 a +0,6 | 1,14–1,40 |

- **El Senado es el control positivo que faltaba.** Su eje supera al nulo
  SCM-FT en 42 %, más que finanzas (≈30 %) y mucho más que las redes
  sociales (1,5–7 %).
- **CoW no tiene eje más allá del nulo SCM-FT en ninguna ventana.** Contra
  SRGM-FT sí lo tiene (14–40 %). Lo que parece bipolaridad se explica por
  cuántas alianzas y cuántos conflictos tiene cada país, no por dos bloques.
  Ver el diagnóstico de abajo antes de afirmarlo.

## Diagnóstico: cuánta libertad le queda al nulo

Un nodo cuyas aristas son todas positivas (o todas negativas) queda fijado
en el nulo SCM-FT: los signos de sus aristas no varían entre muestras. Si
muchos nodos están fijados, el nulo reproduce casi los mismos signos que la
red observada y no puede distinguirse de ella. Columnas `null_free_edges`
(aristas con 0,001 < q < 0,999) y `null_pinned_nodes`:

| Red | Nodos fijados | Aristas libres |
|---|---|---|
| Senado | 6 % | 84 % |
| CoW (13 ventanas) | 40–66 % | 9–42 % |
| Bitcoin OTC | 79 % | 40 % |
| Macrophage | 46 % | 48 % |

En CoW, la mitad de los países solo tiene alianzas (o solo conflictos) en
cada ventana, y entre la mitad y el 90 % de las aristas tiene el signo casi
fijado por el nulo. Por eso **"CoW no tiene eje más allá de SCM-FT" no
equivale a "CoW no tiene bloques"**. Significa que, dados los grados con
signo de cada país, el ordenamiento en bloques no agrega nada, pero ese
condicionamiento deja muy poca libertad. El Senado, con 84 % de aristas
libres, es donde el test tiene potencia real, y ahí el eje es fuerte.

**Consecuencia para el paper.** La potencia del test contra SCM-FT depende
de la fracción de aristas libres, y hay que reportarla junto a cada
resultado. Las redes sociales (Bitcoin, 40 %) y las financieras también
deben leerse con esta cifra al lado. Tabla para todas las redes en
`docs/null-power.md`.

## Pendiente

- `cow-sliding` (51 ventanas) está construida pero no corrida.
- El Senado no trae la afiliación partidaria en el archivo. Sin ella no se
  puede comprobar si los lados del eje coinciden con los partidos.

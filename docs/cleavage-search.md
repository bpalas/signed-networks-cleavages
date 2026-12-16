# Búsqueda de clivajes: cuatro cláusulas, niveles y ranking contra el nulo (2026-12-17)

> Las cuatro "cláusulas" de este documento (eje, bandos, simetría, extensión)
> no son las de la tesis: las cuatro miden el antagonismo de la bipartición,
> es decir, Cl1. Sirven como tamizaje de Cl1 con el nulo SCM-FT. La
> definición de clivaje de la tesis (DF4, Cl1 a Cl4) está en `docs/df4.md`, y
> lo que aquí se llama "fuerte" corresponde a polarización estructural en la
> escala de la tesis.

## Qué hace

`julia/cleavage_search.jl` calcula, para cada red y periodo, cuatro estadísticos
en la red observada y en muestras del nulo SCM-FT (50 si n ≤ 2.000, 20 hasta
20.000, 5 sobre eso). `scripts/cleavage_search.py` aplica las cláusulas, asigna
un nivel y ordena las redes.

```bash
julia --project=julia/SignedRoles julia/cleavage_search.jl results/<dir>/out.csv data/processed/*/*.edges.arrow
.venv/bin/python scripts/cleavage_search.py results/<dir> results/<dir>/out.csv
```

Operador: adjacencia signada normalizada con regularización de grado,
`(D+τI)^{-1/2} A (D+τI)^{-1/2}` con τ = grado medio (`SEARCH_OPERATOR=adjacency`
para la adjacencia cruda). La partición es el signo del autovector principal.

## Cláusulas

| Cláusula | Pregunta | Regla |
|---|---|---|
| Potencia (puerta) | ¿El nulo puede decir algo? | fracción de aristas libres ≥ 0,40; si no, **indeterminado** |
| C1 Eje | ¿Hay una dirección de conflicto más fuerte que en el nulo? | z(λ₁) ≥ 3 y λ₁ ≥ 1,05 × media nula |
| C2 Bandos | ¿Partir por el eje explica los signos mejor que en el nulo? | z(frustración) ≤ −3 (el nulo también optimiza su partición) |
| C3 Simetría | ¿Son dos bandos comparables y no un grupo contra el resto? | 2·min(masa de u₁² por lado) ≥ 0,5 |
| C4 Extensión | ¿El clivaje abarca a la red o a un puñado de nodos? | razón de participación del autovector corregido por grado ≥ 0,30 |

## Niveles

| Nivel | Condición | Lectura |
|---|---|---|
| **Fuerte** | C1–C4 | dos bandos amplios y comparables, más allá del nulo |
| **Débil** | C2 y al menos otra, pero no las cuatro | hay bandos, pero asimétricos o localizados (columna `failed`) |
| **Eje sin bandos** | C1 sin C2 | dirección dominante que no reparte los signos en dos bandos (minoría, conflicto multipolar) |
| **Sin clivaje** | resto, con potencia | |
| **Indeterminado** | potencia < 0,40 | la ausencia no se puede afirmar |

Índice para el ranking: `simetría × caída relativa de frustración frente al
nulo`, (f_nulo − f_obs)/f_nulo, truncado en 0. Es un tamaño de efecto: no crece
con n, a diferencia de los z. Las redes se ordenan por nivel y luego por índice.
Las redes con nulo inadecuado (finanzas: correlaciones) o signos inválidos
(competencia) van al final, marcadas.

## Resultados (`results/2026-12-17-search/ranking.csv`)

| Nivel | Redes |
|---|---|
| Fuerte | partidos eslovenos (0,75), Convote (0,74), New Guinea (0,45), copatrocinio del Senado (0,45; 22/22 periodos), votaciones del Senado (0,36; 108 informativos), Senado 108 (0,32); los tres sintéticos plantados |
| Débil | bitcoin-otc (Gallo): bandos simétricos pero localizados (extensión 0,01), con potencia justo en el límite (0,40) |
| Eje sin bandos | Cranium machos y hembras: eje de minoría (simetría 0,11), la partición no reduce la frustración |
| Sin clivaje | Sampson (eje en 2/5 periodos, n ≤ 18), flying teams (multipolar), eastern college, CoW, OmniPath, TRRUST, CollecTRI, ARef, Epinions, Slashdot, Wikipedia, Reddit |
| Indeterminado | bitcoin-alpha, bitcoin-otc, wikiconflict, Lemmy, Collins, Newcomb, ARef levadura |
| Fuera (nulo inadecuado) | FF49 en sus cinco variantes: "fuerte" contra SCM-FT, artefacto contra el nulo factorial (`docs/correlation-null.md`) |

Lectura:

1. Todo el control positivo político es fuerte, y los tres plantados también.
   La regla recupera lo que debe recuperar.
2. Fuera de la política, solo New Guinea es fuerte. Cranium tiene eje pero no
   bandos, que es la distinción que el conteo de ejes solo no hacía.
3. Con el operador regularizado, las redes en línea grandes pasan de
   "indeterminado por localización" a **sin clivaje con potencia** en
   Wikipedia y Reddit: el autovector deja de concentrarse en hubs (extensión
   0,19–0,24) y aun así la partición no reduce la frustración (z entre +0,6 y
   +6,5). En Slashdot (0,05) y Epinions (0,00) la localización persiste, así
   que su "sin clivaje" es más débil.

## Debilidades

- Umbrales provisionales (z = ±3, simetría 0,5, extensión 0,30). Los
  sintéticos plantados pasan con margen, pero falta una calibración sobre una
  grilla de β, c y heterogeneidad de grado, como en `docs/null-power.md`.
- C1 con z sobre 5 réplicas en redes grandes es una aproximación gruesa.
- Las redes de ≤ 20 nodos (Sampson) tienen poca potencia para z ≥ 3 aunque los
  bandos sean visibles (simetría 0,83, caída de frustración clara).
- Una sola bipartición: flying teams y redes multibloque necesitan la versión
  con k ejes.

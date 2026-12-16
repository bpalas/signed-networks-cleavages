# Dominios nuevos: juegos, genética, cerebro y clima (2026-12-17)

## Pregunta

¿Aparece un clivaje fuera de la política en redes donde sería plausible
(alianzas en guerra, dipolos climáticos, redes cerebrales anticorrelacionadas)
y no aparece donde no debería (interacciones genéticas)? Se corre el buscador
de `docs/cleavage-search.md` sin cambios.

## Fuentes y construcción

`scripts/fetch_cleavage_sources.py` descarga a `data/raw/<fuente>/` con un
`.source.json` por archivo; `scripts/build_extra.py` arma las redes
(`python/signed_roles/builders/extra.py`).

| Red | Fuente | Signo | Tamaño |
|---|---|---|---|
| `travian-30d`, `travian-weekly` | UCF IAL, Travian, 30 días de diciembre 2009 (Hajibagheri et al. 2015) | signo de (mensajes + comercio − ataques) por par; empates fuera | 4.612 jugadores, 98 mil aristas, 33 % negativas |
| `costanzo-exe`, `-nxn`, `-global` | Costanzo et al. 2016, Data File S2 (formato matriz, espejo del Boone lab) | ε ≤ −0,12 negativa, ε ≥ 0,16 positiva [verificar cortes]; alelos promediados por gen | 717 / 4.448 / 5.281 genes, ~90 % negativas |
| `hcp-schaefer{100,200,400}-raw` | BrainSpace, FC promedio de HCP en reposo | signo de r, 10 % de pares con mayor \|r\| | 0 % negativas |
| `hcp-schaefer{k}-gsr` | ídem, quitando el modo global de la matriz (análogo a regresión de señal global) | ídem | 18–19 % negativas |
| `ersst-15y-top2` | NOAA ERSST v5, anomalías mensuales 1950–2024, grilla 4°, \|lat\| ≤ 60 | signo de r tras quitar tendencia lineal, 36 mil pares con mayor \|r\| (~1,6 %), ventanas de 15 años | ~2.100 celdas, 1–3 % negativas |
| `ersst-15y-top2-moderemoved` | ídem, quitando además el primer componente | ídem | 2–9 % negativas |

Nulos para redes de correlación (`docs/correlation-null.md`): modelo factorial
con k de Marchenko–Pastur, cargas libres o no negativas, y el mismo
procesamiento que la red observada. Para HCP no hay series de tiempo; el nulo
se ajusta a la matriz y simula 1.200 frames [verificar] (`brain_null/`). Para
ERSST se usa `scripts/build_correlation_null.py --config configs/climate_ersst.yaml`
(`climate_null/`, 10 réplicas por ventana).

**Kéfi (intermareal chileno) no se pudo bajar:** la API de Dryad responde 401
a clientes anónimos y la descarga directa 403. Hay que bajar a mano
`chilean_NTIpos.txt`, `chilean_NTIneg.txt`, `chilean_TI.txt` y
`chilean_metadata.xls` desde doi:10.5061/dryad.b4vg0 a `data/raw/kefi_chile/`.

## Resultados (`results/2026-12-17-search/extra/ranking.csv`)

| Red | Nivel | Clave |
|---|---|---|
| Travian 30 días | sin clivaje | la partición reduce la frustración (z = −4,6), pero un bando tiene el 9 % del peso: no hay dos coaliciones |
| Travian semanal | sin clivaje | 4 semanas, ninguna con eje |
| Costanzo ExE, NxN, global | sin clivaje | sin eje ni bandos; control negativo correcto |
| HCP crudo | indeterminado | no hay aristas negativas: sin conflicto que medir |
| HCP con modo global removido | fuerte (100), débil (200, 400) | **igual que su nulo sin oposición** |
| ERSST (ambas variantes) | indeterminado | potencia del nulo 0,03–0,30 según ventana |
| ERSST sin pares a < 2.000 km | débil en 1980–2024 | dipolo real (el nulo no negativo no lo produce), pero localizado |

### HCP: el mismo artefacto que FF49

La matriz de conectividad promedio no tiene anticorrelaciones (0,4–2 % de
entradas negativas, ninguna en el 10 % más fuerte). Al quitar el modo global
aparecen 19 % de aristas negativas y un clivaje. Pero el nulo con cargas no
negativas, que por construcción no tiene ninguna oposición entre redes
cerebrales, da el mismo resultado tras la misma operación:

| Parcelación | Índice observado | Nulo no negativo | Nulo libre | Nivel obs. / nulo no neg. |
|---|---|---|---|---|
| Schaefer 100 | 0,47 | 0,52 | 0,47 | fuerte / fuerte (20 de 20) |
| Schaefer 200 | 0,27 | 0,23 | 0,23 | débil / débil |
| Schaefer 400 | 0,17 | 0,21 | 0,23 | débil / débil |

El "clivaje" red por defecto contra red de tarea, en estos datos, lo crea la
remoción del modo global. Es el mismo mecanismo que en FF49 con el modo de
mercado, y coincide con el debate conocido sobre regresión de señal global
y anticorrelaciones (Murphy et al. 2009 [verificar]). El buscador no lo
detecta solo: lo detecta la comparación con el nulo factorial adecuado.

### ERSST: la construcción pierde el dipolo

Con el 1,6 % de pares más correlacionados, casi todas las aristas son
positivas entre celdas vecinas (autocorrelación espacial). Las
teleconexiones negativas de El Niño son más débiles y quedan fuera: 1–3 % de
negativas, potencia del nulo SCM-FT de 0,03 a 0,30. Ninguna ventana es
informativa. El nulo libre genera más negativas (6 %) que la red observada y
el no negativo ninguna, así que tampoco hay exceso de oposición respecto del
nulo factorial. Este resultado es de la construcción, no del clima: no se
puede afirmar que el dipolo no sea un clivaje.

### ERSST sin pares vecinos: aparece un dipolo real, localizado

`ersst-15y-far2000` excluye los pares a menos de 2.000 km antes de elegir los
36 mil más correlacionados (`min_distance_km` en `configs/climate_ersst.yaml`).
Las negativas suben a 14–37 % y la partición reduce fuertemente la
frustración en todas las ventanas:

| Ventana | Negativas | Potencia | z frustración | Simetría | Extensión | Índice | Nivel |
|---|---|---|---|---|---|---|---|
| 1950–1964 | 14 % | 0,28 | −22 | 0,06 | 0,22 | 0,04 | indeterminado |
| 1965–1979 | 14 % | 0,34 | −46 | 0,09 | 0,25 | 0,07 | indeterminado |
| 1980–1994 | 37 % | 0,72 | −75 | 0,57 | 0,24 | 0,50 | débil (localizado) |
| 1995–2009 | 25 % | 0,63 | −51 | 0,25 | 0,28 | 0,20 | débil (asimétrico, localizado) |
| 2010–2024 | 23 % | 0,47 | −42 | 0,20 | 0,27 | 0,17 | débil (asimétrico, localizado) |

Contra los nulos factoriales (10 réplicas por ventana):

- El nulo de cargas libres, que conserva los dipolos, reproduce los mismos
  números (índice 0,54 en 1980–1994, 0,24 y 0,17 después). La estructura
  observada queda explicada por sus factores, como se espera.
- El nulo de cargas no negativas, que solo permite grupos que covarían
  positivamente, no produce **ninguna** arista negativa entre los 36 mil pares
  más fuertes en ninguna réplica. Las anticorrelaciones observadas no se
  pueden obtener sin un factor con signos opuestos.

Es la diferencia clave con FF49 y HCP: ahí el nulo no negativo, pasado por el
mismo preprocesamiento, reproducía el clivaje; aquí no, porque no se quita
ningún modo. El clima tiene una oposición genuina entre regiones, pero como
clivaje es débil: localizado (extensión ≈ 0,25, el dipolo del Pacífico
tropical y no el océano entero) y, salvo en 1980–1994, asimétrico. Que la
ventana más fuerte contenga El Niño de 1982–83 calza con un dipolo ENSO, pero
falta verificarlo mapeando los bandos [verificar].

Dos salvedades: la exclusión de 2.000 km es una decisión de construcción que
cambia el resultado (sin ella la red es indeterminada), y las ventanas de
1950–1979 tienen poca potencia, en parte porque ERSST está más suavizado en
esos años [verificar].

## Lectura para el paper

1. Juego, genética y cerebro no tienen clivaje real. El clima tiene una
   oposición genuina (el nulo sin oposición no la produce), pero solo como
   clivaje débil y localizado. Fuera de la política, el clivaje fuerte sigue
   limitado a grupos pequeños con facciones.
2. HCP es un segundo caso, independiente de finanzas, en que una red de
   correlación muestra un clivaje que es un artefacto del preprocesamiento.
   Refuerza que en redes de correlación el nulo factorial es obligatorio.
3. Travian muestra antagonismo estructurado (z de frustración −4,6) sin dos
   bandos: la agresión se concentra sobre un grupo minoritario. Es el mismo
   patrón de "eje de minoría" que Cranium.

## Debilidades y siguiente paso

- ERSST: mapear los bandos para confirmar que son el dipolo ENSO, y probar
  la sensibilidad a la distancia mínima (1.000, 2.000, 4.000 km).
- Travian: buena parte de los ataques serían saqueos a jugadores inactivos
  [verificar]. Agregar a nivel de alianza, con los archivos de comunidades,
  para medir guerras entre coaliciones. Falta confirmar si esas comunidades
  son alianzas declaradas o comunidades inferidas.
- Costanzo: los cortes de ε sin p-valor admiten falsos positivos; el formato
  por pares (Data File S1, 432 MB) trae los p-valores.
- HCP: el nulo usa un número nominal de frames; con series individuales se
  podría ajustar a datos reales.

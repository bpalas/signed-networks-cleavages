# Supra-Laplaciana con signo: prototipo

Idea: en vez de estimar un eje por periodo y después emparejar los bandos de
un periodo con los del siguiente, se arma un solo operador para todos los
periodos. Cada periodo es una capa de una red multiplex (los mismos nodos,
varias capas de relación) y cada nodo queda unido a su copia del periodo
siguiente. La construcción sigue a Froyland, Kalia y Koltai
(arXiv 2409.11984), que la usan con pesos no negativos. Aquí cada bloque es
una Laplaciana con signo.

## Construcción

- Bloque del periodo t: Laplaciana con signo normalizada,
  `L_t = I - D^-1/2 W_t D^-1/2`, con D el grado absoluto. Su espectro está en
  [0, 2], así que periodos de tamaño muy distinto pesan lo mismo.
- Acople: peso ω, sin signo, entre las copias de un nodo en periodos
  consecutivos donde está activo. Un nodo que cambia de bando entre t y t+1
  paga ω.
- Propiedad: el valor propio mínimo es 0 solo si todas las capas están
  balanceadas y las copias acopladas mantienen su bando. Los bandos de todo el
  espacio-tiempo salen del signo del vector propio inferior, sin emparejar
  periodos.
- Modos: los k vectores propios inferiores. Si uno se concentra en un tramo
  de periodos, ese tramo tiene un eje propio: un régimen.

Código:
- `julia/SignedRoles/src/supra.jl`.
- Corrida: `julia/supra.jl <out.csv> <red.edges.arrow>`, con ω en
  `SUPRA_OMEGAS` y el número de modos en `SUPRA_MODES`.
- Resumen: `scripts/supra_summary.py`.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/supra.yaml
```

Tarda menos de un minuto.

## Control sintético (planted-temporal-n1000)

La red tiene 1000 nodos en 20 periodos, con dos bandos plantados y nodos
neutros. 272 nodos cambian de bando en algún periodo, entre 10 y 28 por
transición.

| ω | Capas efectivas | Acierto supra | Acierto por periodo (emparejado) | Cambios de bando por transición |
|---|---|---|---|---|
| 0,1 | 1,1 | 0,81 | 0,83 | 0,14 |
| 1 | 19,0 | **0,97** | 0,83 | 0,05 |
| 3 | 19,7 | **0,98** | 0,83 | 0,03 |
| 10 | 20,0 | 0,97 | 0,83 | 0,02 |
| 100 | 20,0 | 0,93 | 0,83 | 0,003 |

Columnas:
- *Capas efectivas*: exp de la entropía de la masa del vector propio por capa.
- *Acierto supra*: bandos plantados recuperados por la supra-Laplaciana, con
  una sola orientación global.
- *Acierto por periodo*: el eje de cada periodo por separado, con la mejor
  orientación elegida periodo a periodo. Sin ese emparejamiento cae a 0.

Lectura:
- Con ω entre 1 y 10, la supra-Laplaciana recupera el 97–98 % de los bandos,
  contra el 83 % del eje por periodo.
- Los cambios de bando que marca, entre 2 % y 5 % por transición, son del
  orden de los cambios plantados. El eje por periodo marca 29 %, casi todo
  ruido.
- Con ω chico, el vector se concentra en una sola capa.
- Con ω muy grande, congela los bandos y pierde a los que cambian.
- ω se elige donde la masa ya se reparte entre las capas: es el criterio de
  Froyland et al., que buscan el ω mínimo en que se equilibran el espectro
  espacial y el temporal.

## Senado de EE.UU., votaciones nominales (congresos 1 a 110, 1789–2009)

### El vector propio inferior se concentra en el tiempo

Aun con ω = 100, la masa se reparte en unas 23 de 110 capas. Con ω = 1, el
99 % de la masa está en los congresos 37 a 55 (1861–1899). Aun así:
- **Concordancia de los bandos con el partido:** 0,85 con la supra-Laplaciana
  frente a 0,84 con el eje por periodo.
- **Forma en U por época:** alta entre 1861 y 1933 (0,96–0,97), baja entre
  1949 y 1989 (0,57–0,72), y vuelve a subir después de 1989.

Esa forma es la conocida para la polarización partidaria del Senado.

### Los modos son regímenes y coinciden con los sistemas de partidos

| Modo (ω = 1) | λ | Congresos con más del 5 % de la masa | Años |
|---|---|---|---|
| 1 | 0,090 | 44–51 | 1875–1891 |
| 2 | 0,130 | 55–61 | 1897–1911 |
| 3 | 0,155 | 25–29 | 1837–1847 |
| 4 | 0,178 | 4–8 | 1795–1805 |
| 5 | 0,196 | 42–52 | 1871–1893 |
| 6 | 0,224 | 34–38 | 1855–1865 |
| 7 | 0,226 | 96–110 | 1979–2009 |
| 8 | 0,233 | 107–110 | 2001–2009 |

Correspondencia con los sistemas de partidos:

| Modo | Periodo | Sistema |
|---|---|---|
| 4 | 1795–1805 | Primer sistema (federalistas contra republicanos) |
| 3 | 1837–1847 | Segundo (whigs contra demócratas) |
| 6 | 1855–1865 | Guerra Civil |
| 1 y 5 | 1871–1893 | Tercero |
| 2 | 1897–1911 | Cuarto |
| 7 y 8 | 1979–2009 | Polarización moderna |

[verificar las fechas de los sistemas de partidos con la literatura]

**Entre 1933 y 1977 ningún modo inferior se concentra**: el New Deal y la
coalición conservadora no dejan un eje partidario persistente. Con ω = 10
aparecen los mismos tramos.

Los modos no usan el partido: salen solo de los signos y del acople.

## Qué aporta frente a las cláusulas actuales

- **Cl3 sin emparejamiento.** Hoy la Cl3 compara el eje de periodos
  consecutivos y corrige el signo global. Aquí los bandos son consistentes
  por construcción, y un cambio de bando es un costo explícito del operador.
- **Quiebres.** El tramo de un modo y los cambios de bando que el acople paga
  marcan dónde cambia el eje. Hoy el quiebre hay que suponerlo.
- **Regímenes.** La concentración temporal de la que advierten Froyland et
  al. aquí es un resultado: cada régimen de clivaje es un modo.

## Pendiente

1. **Nulo.** Permutar los signos dentro de cada capa y comparar λ_1, la
   concentración y los tramos de los modos. Sin esto no hay veredicto.
2. **Temas × tiempo.** Acoplar también entre capas de tema; Travian tiene
   temas y periodos. La pregunta es si un mismo eje es barato para todos los
   temas (Cl2).
3. **Elección de ω.** Automatizar el criterio de equilibrio espectral.
4. **Teoría.** Las cotas de Cheeger espacio-temporales de Froyland et al. son
   para pesos no negativos; falta la versión con signo.
5. **Nodos que entran y salen.** Hoy solo se acoplan copias en periodos
   consecutivos. Un nodo ausente un periodo pierde el acople.

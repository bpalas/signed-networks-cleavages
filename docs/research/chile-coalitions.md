# B10 · Coalición de los actores de Chile v5

[#39](https://github.com/bpalas/signed-networks-cleavages/issues/39). La tabla y las reglas
del 24 de diciembre de 2026 se construyeron **sin leer signos, bandos ni pronósticos**. La
comparación se calculó al día siguiente.

> **Resultado.** No se encontró estructura adicional a la coalición. El eje aprendido de los
> signos acierta casi lo mismo que la coalición o el polo de cada actor. Congelado desde el
> bloque anterior tampoco los supera. Es exploratorio: los temas aún no están validados
> ([#25](https://github.com/bpalas/signed-networks-cleavages/issues/25),
> [#29](https://github.com/bpalas/signed-networks-cleavages/issues/29)).

## Qué contiene

Una fila por actor del padrón (606) y semestre, de 2014H1 a 2025H2, con partido, cupo
de los independientes, coalición, polo, pertenencia de su coalición al gobierno, cargo
en el gabinete, fuente y fechas. Vale el partido del 1 de abril o del 1 de octubre, así
que el primer semestre de 2018 y de 2022 corresponde al gobierno que asumió en marzo.

La tabla por actor queda en `data/interim/chile_coalitions.csv`, fuera de Git. Aquí se
publican solo la [cobertura](chile-coalitions.csv) y las reglas.

| Archivo | Contenido |
|---|---|
| [coalitions.csv](../../configs/chile/coalitions.csv) | Partidos de cada coalición, con inicio, término y página de origen |
| [parties.csv](../../configs/chile/parties.csv) | Fundación, disolución y polo de cada partido |
| [governments.csv](../../configs/chile/governments.csv) | Presidencias y partidos de gobierno |
| [senate_changes.csv](../../configs/chile/senate_changes.csv) | Cambios de partido de senadores descritos en las notas de cada legislatura |

## Fuentes, por prioridad

1. [Cámara de Diputados](https://opendata.camara.cl), militancias con fecha.
2. Notas sobre cambios de partido en el Senado y anexos de gabinetes (Wikipedia).
3. Listas de cada período legislativo (Wikipedia). De los diputados solo se usa el cupo
   de los independientes cuando la Cámara dice «independiente».
4. Fichas biográficas de Wikipedia, con precisión de año, y Wikidata.

El servicio del Senado bloquea el acceso automático y no se usó. Los artículos de prensa
del corpus tampoco se usaron, para no derivar la etiqueta de los mismos textos.

Cada etiqueta declara su evidencia. **Fechada**: una fuente cubre ese día. **Extendida**:
el dato fechado más cercano está a cuatro años o menos. **Sin fecha**: la fuente da un
único partido sin fechas. Nunca se asigna un partido antes de su fundación.

## Cobertura

Actores con coalición en algún semestre en que se les menciona, y parte de las menciones
que representan (de cualquier signo, incluidas las neutras).

| Bloque | Actores | Con coalición | Sin coalición | Menciones | Menciones, solo evidencia fechada |
|---|---:|---:|---:|---:|---:|
| 2014–2017 | 511 | 381 | 130 | 83,4 % | 70,5 % |
| 2018–2021 | 569 | 442 | 127 | 86,2 % | 75,0 % |
| 2022–2025 | 588 | 485 | 103 | 89,0 % | 73,4 % |

Casi todos los que faltan en volumen son independientes sin cupo conocido, sobre todo
ministros. No se les atribuye la coalición del gobierno que integran. Eso se registra
aparte, en `in_office`.

## Decisiones discutibles

- Un partido fuera de toda coalición cuenta como su propia coalición.
- Sebastián Piñera figura como independiente en cupo de RN solo durante su mandato.
- Socialismo Democrático y Apruebo Dignidad son coaliciones distintas aunque gobernaron
  juntas. La variante por gobierno las une.
- Unidad por Chile no se codifica como coalición, porque la fuente no da su fecha de
  inicio. La DC queda sola desde diciembre de 2021.
- Demócratas, PDG, Amplitud y Ciudadanos no tienen polo asignado, salvo Demócratas
  dentro de Chile Grande y Unido.
- Chile Vamos, Alianza y sus sucesoras cambian de nombre pero no de núcleo. Comparar
  siempre dentro de un semestre, nunca por nombre entre períodos.

## Protocolo de la comparación, fijado antes de evaluar

**Unidad.** Las mismas parejas reservadas para el eje y para la coalición, solo donde
ambos pronostican. Informar cuántas pierde cada uno y el tipo de evidencia.
La coalición de una pareja se toma en el semestre de cada artículo.

**Pronóstico por coalición.** Acuerdo si ambos comparten etiqueta, conflicto si no. Hay
tres versiones: coalición, polo, y gobierno contra oposición. El eje se compara con la
**mejor de las tres**, elegida en entrenamiento, para no enfrentarlo a un rival débil.

**Medida.** Acierto balanceado, con precisión y sensibilidad por signo. Diferencia
eje − coalición con intervalo del 95 % por remuestreo de actores y artículos. Los nulos y
los mínimos por signo son los de B2 y B4.

**Dentro de la coalición.** Repetir C1 solo en parejas de una misma coalición. Donde no se
alcancen los mínimos por signo, el resultado es indeterminado.

**Lectura.**

| Resultado | Conclusión |
|---|---|
| El intervalo de la diferencia queda sobre cero | El eje predice algo que la coalición no recoge |
| El intervalo incluye cero o queda debajo | No se encontró estructura adicional a la coalición |
| Hay transferencia dentro de coaliciones | Sugiere estructura adicional. No demuestra por sí sola un clivaje |

**Sensibilidad.** Repetir solo con etiquetas fechadas y añadiendo los independientes en
el gabinete como parte del gobierno.

### Lo que el protocolo no fijaba

Decidido el 25 de diciembre de 2026, antes de calcular ningún acierto de la coalición.

- **Temas.** Los reservados del [piloto](chile-v5.md), previsión y seguridad pública, por
  titular. C1 ajusta con el resto del mismo bloque. C2 congela el eje del bloque anterior y
  evalúa parejas ausentes de su entrenamiento, como en B2.
- **Una pareja, un voto.** Por tema y bloque, mayoría dentro del artículo y luego entre
  artículos. La coalición pronostica igual: cada artículo vota «misma» o «distinta» según el
  semestre y decide la mayoría. Un empate o la falta de etiquetas deja la pareja sin pronóstico.
- **Versión rival.** Una por contraste, la de mayor acierto balanceado en las parejas de
  entrenamiento donde pronostican las tres. En C2 se elige en el bloque anterior.
- **Intervalo.** Percentiles de 2.000 remuestreos simultáneos de actores y artículos. Los
  artículos de entrenamiento también se remuestrean y el eje se reajusta. La versión rival
  queda fija. Se omite si más del 5 % de las réplicas no se puede calcular.
- **Nulo de B2.** 9.999 permutaciones de bandos dentro de estratos, la misma para ambos temas,
  p conjunta igual a la mayor de las dos y Holm entre contrastes.
- **Dentro de la coalición.** Solo los artículos en que ambos comparten coalición ese semestre,
  con el mismo eje. Hay transferencia si ambos temas superan el nulo con p ajustada ≤ 0,05.
- **Lectura por contraste.** «El eje predice algo más» exige el intervalo sobre cero en los dos
  temas. Con menos de 30 parejas de algún signo, la celda es indeterminada.
- **Sensibilidad añadida.** Parejas nuevas (en C1, ausentes del entrenamiento del bloque. En C2,
  de todo registro anterior) e intervalo con el eje fijo, sin reajuste.

## Resultado

Se usaron 380.321 votos de artículo y pareja, de 2014H1 a 2025H2. Las relaciones de 2026 se
filtran al leer el archivo y siguen reservadas. Con todas las parejas, el código reproduce los
aciertos del eje publicados en el [piloto](chile-v5.md).

Acierto balanceado en las mismas parejas. La diferencia está en puntos, con su intervalo del 95 %.

| Prueba | Tema | Rival elegido | Parejas (de) | Eje | Coalición | Diferencia |
|---|---|---|---:|---:|---:|---:|
| C1 2014–2017 | Previsión | coalición | 432 (553) | 70,1 % | 71,9 % | −1,7 (−10,5 a 8,5) |
| | Seguridad | coalición | 222 (267) | 69,9 % | 72,0 % | −2,0 (−13,9 a 7,3) |
| C1 2018–2021 | Previsión | polo | 1.337 (1.717) | 74,6 % | 73,8 % | 0,7 (−4,3 a 6,2) |
| | Seguridad | polo | 667 (809) | 83,1 % | 83,6 % | −0,5 (−7,7 a 4,5) |
| C1 2022–2025 | Previsión | polo | 1.034 (1.337) | 71,6 % | 72,0 % | −0,4 (−7,0 a 6,6) |
| | Seguridad | polo | 728 (1.052) | 84,2 % | 82,6 % | 1,6 (−4,5 a 7,6) |
| C2 2014 → 2018 | Previsión | coalición | 496 (1.181) | 62,3 % | 64,5 % | −2,2 (−12,1 a 12,0) |
| | Seguridad | coalición | 256 (501) | 76,0 % | 71,4 % | 4,6 (−12,8 a 22,2) |
| C2 2018 → 2022 | Previsión | polo | 431 (771) | 66,5 % | 74,9 % | −8,4 (−22,9 a 0,6) |
| | Seguridad | polo | 291 (641) | 77,0 % | 81,1 % | −4,2 (−13,9 a 3,1) |

**Lectura fijada.** Los diez intervalos incluyen cero, así que en ningún contraste se encontró
estructura adicional a la coalición. Todas las celdas superan 30 parejas por signo.

- **El eje casi repite la coalición.** En C1 ambos dan el mismo pronóstico en el 84 % al 95 % de
  las parejas. El eje supera con claridad el azar estratificado (p ajustada 0,0005 en los cinco
  contrastes), pero la coalición lo iguala.
- **Ausencia de ventaja no es igualdad.** Los intervalos son anchos. En C1 el extremo superior
  va de 4,5 a 8,5 puntos, así que una ventaja menor del eje pasaría inadvertida.
- **El rival importa.** Contra la etiqueta «coalición», que trata a cada partido sin pacto como
  coalición propia, el eje gana en dos celdas de C1 (previsión 2018–2021 y seguridad 2022–2025).
  Esa ventaja no aparece frente al polo ni al gobierno.
- **C2 2014 → 2018 enfrenta un rival débil.** La regla eligió «coalición» en 2014–2017, cuando las
  tres versiones casi coincidían. En 2018–2021 el polo acierta 74,8 % en previsión y 86,6 % en
  seguridad, más de 10 puntos sobre el eje. El 4,6 a favor del eje no indica una ventaja.

### Dentro de la coalición

La coalición siempre pronostica acuerdo aquí, así que su acierto es 50 % por construcción.

| Bloque | Tema | Parejas (+ / −) | Eje | Intervalo | p sin ajustar | Contraste |
|---|---|---:|---:|---:|---:|---|
| 2014–2017 | Previsión | 260 / 67 | 53,7 % | 44,6 a 67,3 | 0,21 | Indeterminado |
| | Seguridad | 115 / 25 | 53,1 % | 42,2 a 71,4 | 0,38 | |
| 2018–2021 | Previsión | 433 / 147 | 56,1 % | 48,3 a 68,1 | 0,005 | Sin transferencia, p ajustada 0,16 |
| | Seguridad | 193 / 36 | 57,6 % | 44,0 a 77,2 | 0,052 | |
| 2022–2025 | Previsión | 263 / 81 | 51,0 % | 42,4 a 63,7 | 0,38 | Indeterminado |
| | Seguridad | 187 / 26 | 59,5 % | 44,7 a 81,2 | 0,034 | |

Dos bloques quedan indeterminados porque seguridad tiene menos de 30 parejas negativas. En el
único evaluable no hay transferencia según la regla. El eje queda sobre 50 % en las seis celdas,
pero todos los intervalos incluyen ese valor. Es una pista débil, no un resultado.

### Parejas perdidas y sensibilidad

- **Pérdidas.** En C1 la coalición deja sin pronóstico entre el 16 % y el 31 % de las parejas y el
  eje menos del 1 %. En C2 el eje pierde entre el 33 % y el 43 %, por actores que no conocía, y la
  coalición entre el 21 % y el 34 %. Se evalúa entre el 42 % y el 56 % de C2.
- **Evidencia.** Entre el 71 % y el 80 % de las parejas evaluadas tiene todas sus etiquetas fechadas.
- **La lectura no cambia** con solo etiquetas fechadas, con los independientes del gabinete como
  gobierno, con el eje fijo ni en parejas nuevas. En C1, cuatro de las seis celdas de parejas
  nuevas son indeterminadas. La variante del gabinete deja igual la tabla principal, porque solo
  modifica la versión por gobierno y esta no resultó elegida.

[Todas las cifras](chile-coalition-axis.csv), con precisión y sensibilidad por signo. `chosen` marca
el rival elegido y `reading` se refiere a cada celda. `p_holm` vale 1 cuando a un contraste le
falta un tema evaluable.

## Límites

- **La tabla mide si el eje supera a la coalición, no si le suma algo.** Dos predictores igual de
  buenos pueden equivocarse en parejas distintas. Un modelo con ambos queda pendiente.
- Los temas salen del titular y no están validados. La prueba «en otro tema» puede incluir
  conflicto político general, que favorece a ambos predictores.
- En C2 la coalición usa la militancia vigente y el eje es de hace cuatro años. La comparación
  favorece a la coalición.
- Las celdas de C1 y C2 comparten actores y artículos. No son diez pruebas independientes, y los
  intervalos no corrigen por comparaciones múltiples.
- Los signos vienen de un extractor automático. Un error común a todos los temas ayudaría al eje.
- De B2 se usan el nulo y el mínimo por signo, no la calibración, la potencia ni la cobertura del
  50 %. Dos celdas de C2 no llegarían a esa cobertura (previsión 2014 → 2018 y seguridad
  2018 → 2022). B4 sigue abierto y no aporta todavía otro nulo.
- Wikipedia y Wikidata son fuentes secundarias. Falta que una persona revise una muestra.
- Las fichas biográficas se consultaron solo para los actores sin etiqueta más mencionados.
  La cobertura es por eso mejor entre los más visibles.
- El cupo de los independientes es el de una lista por legislatura, sin cambios internos.
- Siete actores comparten nombre con otra persona en las fuentes y quedan sin etiqueta.
- Las fuentes se guardaron el 24 de diciembre de 2026 y se comprueban por SHA-256. Volver
  a descargarlas puede dar datos distintos.

## Reproducción

```bash
python -m scripts.chile_coalitions > docs/research/chile-coalitions.csv
OPENBLAS_NUM_THREADS=1 python -m scripts.chile_coalition_axis > docs/research/chile-coalition-axis.csv
```

La comparación tarda un minuto con 4 procesos. Semilla 271828.

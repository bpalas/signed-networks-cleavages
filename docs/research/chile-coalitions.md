# B10 · Coalición de los actores de Chile v5

Primera parte de [#39](https://github.com/bpalas/signed-networks-cleavages/issues/39),
24 de diciembre de 2026. La tabla y las reglas se construyeron **sin leer signos,
bandos ni pronósticos**. Ninguna comparación con el eje se ha calculado todavía.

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

## Límites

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
```

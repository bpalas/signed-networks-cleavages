# DerStandard · ¿Se repiten las divisiones por asunto entre 2013 y 2021?

## Plan fijado antes de calcular aciertos

Escrito el 24 de diciembre de 2026. Replica en otros años el resultado de
[la guerra y la corrupción en 2022](derstandard-war.md): unos asuntos dividen con fuerza por su
cuenta y otros casi nada. Solo se había mirado la cobertura (votos, artículos, comentarios).
Los datos de 2022 no se usan.

**Asuntos.** La etiqueta más fina de cada artículo de `inland` e `international`. Sin las que
carecen de etiqueta. **Política general** es todo el resto de ambas secciones.

**Tiempo.** Aprender en un semestre y probar en el siguiente, de 2013 S1 → S2 a
2021 S1 → S2. Son 17 ventanas.

**Panel.** Las 2.000 personas con más votos en política en el semestre de entrenamiento, entre las
que tienen al menos 50 en cada sección. Un tamaño similar al de 2022 (1.871).

**Asuntos elegibles.** En el panel, 50.000 votos y 20 artículos en entrenamiento, y 500
comentarios con tres o más votos y 20 artículos en prueba.

**Ventaja propia.** Como en 2022: acierto de los bandos del asunto menos el de los generales,
ambos con 50.000 votos, sobre los mismos comentarios. Media de 10 sorteos de artículos e
intervalo del 95 % con 1.000 remuestreos de artículos.

### Pregunta 1 · ¿Se repite?

Un caso es *fuerte* si su ventaja es ≥ 10 puntos y el intervalo queda por encima de 5. El fenómeno
**se repite** si hay casos fuertes de al menos tres asuntos distintos en al menos tres años
distintos. Se informa la proporción de casos fuertes, no solo los mejores.

### Pregunta 2 · ¿Se puede anticipar?

**Coherencia propia**, medida solo en entrenamiento: correlación de rangos entre los ejes de dos
mitades de artículos del asunto, menos su correlación con los ejes de dos mitades generales.
Las cuatro mitades tienen 25.000 votos. Media de cinco repeticiones. Es alta si el asunto
divide de forma estable y distinta de la política general.

**Se anticipa** si la correlación de Spearman entre coherencia propia y ventaja posterior es ≥ 0,3
y su intervalo del 95 %, remuestreando asuntos completos, excluye el cero.

**Descriptivo.** La misma correlación con la proporción de votos negativos del entrenamiento.
Precisión de acuerdos y conflictos frente al azar en parejas sin comentario común en política
durante el semestre de entrenamiento.

**Límites.** Los casos comparten personas y asuntos. Las etiquetas cambian con la redacción. Los
intervalos no recogen el sorteo de entrenamiento ni la selección de personas.

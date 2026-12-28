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

> **Aclaración del 28 de diciembre.** Los 50.000 votos son un mínimo. Se sortean artículos completos hasta
> alcanzarlos y el último entra entero, así que cada sorteo puede pasarse. El exceso no se midió.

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

## Resultado

**Las dos reglas se cumplen.** Hay 243 casos de 63 asuntos en las 17 ventanas.

- **Se repite.** 82 casos fuertes (34 %), de 38 asuntos y en los nueve años. La mediana de la
  ventaja propia es de 7,4 puntos y el intervalo es mayor que cero en 217 casos. Por año, los
  casos fuertes van de 1 de 25 (2019) a 15 de 25 (2013).
- **Se anticipa.** La correlación entre coherencia propia y ventaja del semestre siguiente es 0,69
  (IC 95 %: 0,57 a 0,78). En el quinto de casos con menor coherencia, el 2 % es fuerte; en el
  mayor, el 82 %. La proporción de votos negativos anticipa menos: 0,34 (0,16 a 0,52).

| Asunto (tres o más semestres) | Semestres | Ventaja media | Mínimo–máximo |
|---|---:|---:|---:|
| Conflicto en Oriente Próximo | 4 | 35,0 | 30,7–38,4 |
| Ucrania (2014–2015) | 4 | 26,1 | 18,2–35,1 |
| Siria | 10 | 19,7 | 4,5–26,8 |
| Rusia | 7 | 18,9 | 13,4–28,1 |
| FPÖ | 15 | 12,2 | 3,2–28,1 |
| EE. UU. | 12 | 7,6 | 3,1–13,0 |
| Justicia | 5 | 3,5 | 1,2–6,3 |
| Reino Unido | 4 | 1,9 | 1,1–3,3 |
| Educación | 3 | −0,8 | −4,0–2,8 |

Con autores no votados en entrenamiento, la ventaja mediana de los casos fuertes pasa de 16,6 a
15,2 puntos.

### Comprobaciones posteriores de la anticipación

No estaban en el plan. La correlación es 0,60 sin los cinco asuntos con más ventaja, 0,77 usando
solo la primera aparición de cada asunto y 0,49 al comparar asuntos dentro del mismo semestre.
Esta última es la más exigente: parte de la relación viene de diferencias entre periodos. Por
semestre va de −0,09 a 0,86.

### Precisión frente al azar en parejas inéditas

Medianas de los 243 casos. «Azar» es la frecuencia del signo en esas parejas. Inédita: sin
comentario común en política en el semestre de entrenamiento; pudieron coincidir antes.

| Bandos | Acuerdos | Conflictos | Conflictos detectados |
|---|---:|---:|---:|
| Del asunto | 87,5 % | 46,7 % | 79 % |
| Política general | 79,7 % | 38,8 % | 68 % |
| Azar | 69,4 % | 30,6 % | |

- El intervalo por personas supera al azar en 206 casos para acuerdos y en 195 para conflictos.
- 24 casos llegan al 70 % en ambos signos, 6 con los bandos generales. Son los que tienen más
  conflicto de base (mediana de 48 % frente a 29 %), y solo en 7 el intervalo entero supera el
  70 %. Elegirlos mirando la prueba no demuestra que se alcance esa precisión de antemano.
- **Ucrania la alcanza en sus cuatro semestres:** conflictos de 71,5 a 75,2 %, con un azar de 35,0
  a 43,3 %, y acuerdos de 89,9 a 94,6 %. Solo en 2014 S1 → S2 el intervalo entero supera el 70 %.

### Lectura y límites

Hay un eje general duradero y algunos asuntos añaden una división estable que ese eje recoge mal.
Los más marcados son conflictos internacionales, pero eso se observó después de calcular.

- La coherencia propia mide si la división **ya existe** en un semestre. Anticipa su continuidad,
  no la aparición de una nueva.
- Son personas muy activas de un solo foro. La votación compartida no identifica posiciones ni
  interacción directa.
- Los casos se solapan en personas y artículos generales. Solo el remuestreo de asuntos lo
  tiene en cuenta en parte.

Tablas: [casos](derstandard-subjects.csv), [precisión](derstandard-subjects-precision.csv) y
[resumen](derstandard-subjects-summary.csv).

```bash
# Tablas Parquet: scripts/derstandard_parquet.py (experimento 01c). Unos 25 minutos.
.venv/bin/python -m scripts.derstandard_subjects --data data/interim/derstandard
```

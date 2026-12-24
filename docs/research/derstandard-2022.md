# DerStandard · Abril–diciembre de 2022: confirmación, quiebre y guerra

## Protocolo fijado antes de abrir los datos

Escrito el 24 de diciembre de 2026, con los resultados de
[persistencia](derstandard-persistence.md) hasta marzo de 2022 ya escritos. De
abril–diciembre de 2022 solo se conocía la cobertura, contada sin leer el signo de los
votos, y la proporción total de negativos por tema. Contrasta C2.

### 1 · Confirmación (principal)

Es la [fijada el 23 de diciembre](derstandard-history.md), sin cambios. La partición de
enero–marzo de 2019 se aplica a `inland` e `international` en 2022 T2, T3 y T4. Criterio
por trimestre: p ajustado ≤ 0,05, ventaja ≥ 2 puntos en ambos temas y acierto mayor que
la regla de frecuencias, con Holm sobre tres contrastes. Como 2022 T1 superó el criterio,
**la predicción es que lo superen los tres**. Otro resultado es «no confirmado».

### 2 · ¿Dura el cambio de octubre de 2021?

Repetir el análisis de quiebres con 16 trimestres. El cambio **dura** si el coeficiente
de octubre de 2021 en `inland`+`international` sigue siendo ≥ 2 puntos y su banda
simultánea excluye el cero.

### 3 · ¿La división de la pandemia anticipa la de la guerra?

Dos particiones de las mismas personas, estimadas en julio–diciembre de 2021, antes de
la invasión del 24 de febrero de 2022:

- **Pandemia:** artículos con etiqueta de coronavirus (`inland` y `panorama`).
- **Política:** `inland` sin esa etiqueta, sorteando artículos completos hasta el mismo
  número de votos. Se promedian 20 sorteos.

Panel: al menos 50 votos en cada conjunto, 8.379 personas. No se usa `international`
para entrenar. Prueba en abril–diciembre de 2022, con comentarios de tres o más votos
del panel y ambos signos, en tres conjuntos: **guerra** (`international` con etiqueta
Ucrania o Rusia, 486 artículos), **resto de `international`** y **`inland` sin
coronavirus**. Medida: acierto balanceado por comentario, igual peso por hilo.

Δ = acierto de Pandemia − acierto de Política, sobre los mismos comentarios.
Intervalo del 95 % con 1.000 remuestreos de artículos.

| Resultado | Lectura |
|---|---|
| Δ guerra ≥ 2 puntos, intervalo > 0, y Δ guerra − Δ resto ≥ 2 puntos, intervalo > 0 | La división de la pandemia **reaparece** en la guerra |
| Solo la primera condición | La pandemia ordena mejor en general, no en particular la guerra |
| Δ guerra ≤ −2 puntos, intervalo < 0 | La guerra sigue la división política anterior |
| Otro caso | Sin diferencia clara |

Las dos primeras lecturas exigen además que Pandemia supere en guerra a su nulo (200
permutaciones de bandos dentro de estratos de tasa negativa y actividad, p ≤ 0,05).

Descriptivo, sin valor confirmatorio: coincidencia entre las dos particiones, regla de
frecuencias, comentarios de autores no votados por el panel en el entrenamiento, y
partición aprendida en artículos de guerra de enero–marzo de 2022 como referencia.

## Límites conocidos

- Los votos heredan el mes del archivo de su comentario.
- Etiquetar no es clasificar: hay debate sobre la guerra y la pandemia sin etiqueta.
- El panel de la parte 3 votó mucho en ambos asuntos en 2021 y no describe al foro.
- Una coincidencia de bandos no identifica posiciones ni causas.

## Resultado

### 1 · Confirmado

Los tres trimestres superan el criterio (p ajustado 0,003). Ventaja de la partición de
2019 sobre el nulo de márgenes fijos, en puntos de acierto balanceado:

| Trimestre | Personas | `inland` | `international` |
|---|---:|---:|---:|
| 2022 T1 (ya publicado) | 741 | 10,9 | 7,1 |
| 2022 T2 | 515 | 14,0 | 11,6 |
| 2022 T3 | 486 | 12,9 | 10,4 |
| 2022 T4 | 578 | 16,5 | 12,2 |

### 2 · El cambio de octubre de 2021 no dura

Con 16 trimestres, su coeficiente en política es de 1,5 puntos (0,4 a 2,7), por debajo de
los 2 exigidos. El cambio respecto a 2019 T1 baja de 16,0 puntos en 2021 T4 a 11,7, 9,7,
6,9 y 5,5 en los cuatro trimestres de 2022. En `sport` y `web`, descriptivo, el
coeficiente sigue en 2,5 (1,2 a 3,8). Las personas comunes varían entre trimestres.

### 3 · La división de la pandemia no anticipa la de la guerra

| Conjunto | Pandemia | Política | Δ en puntos (IC 95 %) |
|---|---:|---:|---:|
| Guerra | 58,3 % | 57,6 % | +0,7 (−0,3 a 1,7) |
| Resto de `international` | 57,2 % | 64,1 % | −6,9 (−7,7 a −6,1) |
| `inland` sin coronavirus | 55,6 % | 67,7 % | −12,1 (−13,0 a −11,1) |

Según la regla fijada, **sin diferencia clara**. La hipótesis de que la división de la
pandemia reaparece en la guerra no se sostiene. Lo que distingue a la guerra es que la
partición política pierde ahí su ventaja (Δ guerra − Δ resto = 7,6 puntos, 6,2 a 8,8).

Descriptivo: en comentarios comunes, una partición aprendida en artículos de guerra de
enero–marzo de 2022 acierta el 71,6 %, frente al 58,1 % de Pandemia y el 57,5 % de
Política. Es compatible con una división propia de la guerra, en buena parte transversal a
las dos anteriores. Es una lectura posterior y requiere su propio contraste: aprender
en el mismo asunto favorece a esa partición, y recoge también votos previos a la invasión.

## Precisión por signo frente al azar

Añadido **después** de abrir los datos. Descriptivo. Una pareja es acuerdo o conflicto
según la mayoría de sus comentarios comunes del trimestre en ese tema. Sin empates. La
partición de 2019 T1 predice acuerdo dentro del bando y conflicto entre bandos. «Azar» es
la frecuencia del signo. Barajar los bandos dentro de estratos da lo mismo (diferencia
menor de 0,6 puntos). Intervalos con 1.000 remuestreos de personas.

Todas las parejas:

| Trimestre y tema | Acuerdos: precisión / azar | Conflictos: precisión / azar | Veces el azar en conflictos |
|---|---:|---:|---:|
| 2019 T2 `inland` | 95,9 / 84,7 % | 29,6 / 15,3 % | 1,9 |
| 2022 T1 `inland` | 95,5 / 91,7 % | 13,2 / 8,3 % | 1,6 |
| 2022 T2 `inland` | 95,2 / 90,6 % | 15,4 / 9,4 % | 1,6 |
| 2022 T3 `inland` | 95,6 / 91,9 % | 12,8 / 8,1 % | 1,6 |
| 2022 T4 `inland` | 96,3 / 91,1 % | 15,5 / 8,9 % | 1,7 |
| 2022 T2 `international` | 95,8 / 92,6 % | 11,3 / 7,4 % | 1,5 |
| 2022 T3 `international` | 95,7 / 92,1 % | 12,3 / 7,9 % | 1,6 |
| 2022 T4 `international` | 95,9 / 92,3 % | 12,4 / 7,7 % | 1,6 |

- Los bandos superan al azar en ambos signos en los 15 trimestres (p = 0,001 en cada
  celda, el mínimo posible, sin ajustar).
- **La precisión en conflictos es baja.** De cada 100 conflictos pronosticados en 2022 T2–T4
  se observan entre 11 y 16. El eje detecta entre el 69 y el 77 % de los conflictos, a costa
  de muchas falsas alarmas. La precisión alta en acuerdos se debe sobre todo a que los
  acuerdos son nueve de cada diez parejas.
- En parejas sin comentario común en 2019 T1 los conflictos aciertan entre 13,7 y 19,1 %
  frente a 10,0–12,6 % del azar. En 2022 T3 el intervalo por personas incluye el azar en
  ambos temas. Esas parejas pudieron coincidir en trimestres intermedios.

Tablas: [precisión](derstandard-precision.csv), [confirmación](derstandard-persistence-reserved.csv),
[fechas](derstandard-breaks-2022.csv), [cambios](derstandard-changes-2022.csv),
[guerra](derstandard-war.csv) y su [resumen](derstandard-war-summary.csv).

## Reproducción

```bash
.venv/bin/python -m scripts.derstandard_persistence --reserved --workers 2
.venv/bin/python -m scripts.derstandard_war
.venv/bin/python -m scripts.derstandard_breaks --reserved
.venv/bin/python -m scripts.derstandard_precision
```

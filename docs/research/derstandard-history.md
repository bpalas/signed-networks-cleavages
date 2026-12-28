# DerStandard · ¿Desde cuándo existe la división de 2019?

> **Actualización de la reserva.** Según el informe paralelo del experimento 09,
> el equipo abrió la reserva en otra rama el 24 de diciembre y ya examinó
> 2013–2018 y abril–diciembre de 2022. Esta copia conserva el protocolo original.
> El [informe de 2022](derstandard-2022.md) trae esos resultados. Para confirmar
> hipótesis nuevas hacen falta datos independientes. Véase la [lectura de 2015 y 2021](derstandard-memory.md).

## Protocolo fijado antes de calcular aciertos

Escrito el 23 de diciembre de 2026. Complementa la [prueba de persistencia](derstandard-persistence.md),
que sigue los bandos de 2019 hacia delante. Aquí se miran los años anteriores y se
reserva una muestra para confirmar aquella prueba. Contrasta C2.

**Qué se había visto.** Los resultados del [piloto y su réplica](derstandard-pilot.md),
ambos de 2019, y el protocolo de persistencia, sin sus resultados. De los demás
trimestres, solo cobertura, calculada sin leer el signo de los votos. También se
conocía la proporción total de votos negativos por tema en 2013–2022.

**Preguntas.**

1. ¿La partición de enero–marzo de 2019 ordena también los años anteriores?
2. ¿La división de cada año era ya igual de fuerte, a igual cobertura?

**Trimestres.** Enero–marzo de 2013 a 2018, la misma época del año que el origen.
Los demás trimestres de 2013–2018 no se analizan en esta prueba.

| Enero–marzo | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 |
|---|---:|---:|---:|---:|---:|---:|
| Personas en el panel del trimestre | 761 | 621 | 675 | 949 | 1.000 | 1.908 |
| De ellas, también en el panel de 2019 | 223 | 217 | 277 | 442 | 552 | 1.038 |
| Comentarios, `inland` | 17.902 | 11.710 | 12.644 | 24.192 | 41.367 | 99.837 |
| Comentarios, `international` | 9.656 | 6.153 | 13.961 | 17.737 | 35.002 | 41.243 |
| Comentarios, `sport` | 10.765 | 7.260 | 8.367 | 14.169 | 16.106 | 32.049 |
| Comentarios, `web` | 7.466 | 4.405 | 5.828 | 11.822 | 12.883 | 26.452 |

Se cuentan comentarios con tres o más votos de las personas en común. Los evaluables
serán menos, porque también necesitan ambos signos.

**Mínimo para interpretar.** Por tema, 200 personas en común, 500 comentarios
evaluables y al menos un 10 % de las personas en el bando menor. Si algo falta, el
caso es indeterminado y entra en Holm con p = 1.

## Pregunta 1 · La partición de 2019 hacia atrás

Personas, temas reservados, medida y nulo iguales a los de la prueba de persistencia.
La regla de frecuencias usa las tasas de 2019. Un año se supera con las tres
condiciones del piloto: p ajustado ≤ 0,05, ventaja de al menos 2 puntos en ambos
temas y acierto mayor que el de la regla de frecuencias. Holm sobre 12 contrastes,
dos pares por seis años.

Informar además, en las mismas personas y comentarios, el acierto de la partición
estimada en ese año con sus cuatro temas de entrenamiento y su panel completo. Es la
referencia para distinguir una división ausente de una división distinta.

**Autores nuevos.** Repetir solo con comentarios de autores que el panel no votó en
enero–marzo de 2019, en ninguno de los seis temas. En `inland` son entre 4.307 y
13.016 comentarios por año antes de exigir ambos signos. Si la ventaja desaparece,
la partición podría recoger simpatías por autores concretos.

## Pregunta 2 · Fuerza de la división en cada año

El panel de 2014 tiene un tercio de las personas de 2019 y muchos menos votos. Con
menos datos la partición se estima peor, y eso puede parecer una división naciente.
Por eso cada año se compara con 2019 **recortado a la misma cobertura**.

1. Medir la fuerza de un año con la partición estimada en él, sobre su panel completo.
   Es el acierto en el tema reservado menos la media de 200 permutaciones de los bandos
   dentro de estratos de tasa negativa (quintos) y actividad (cuartos).
2. Sortear en 2019 tantas personas como tenga el panel de ese año. Retirar artículos
   completos al azar en cada tema hasta igualar su número de votos. Si 2019 queda por
   debajo en algún tema, recortar ese año de la misma forma.
3. Volver a estimar la partición y medir la fuerza. Repetir 999 veces.
4. El valor p es la proporción de recortes de 2019 con fuerza menor o igual que la del
   año, contando el propio dato. Tomar el mayor de los dos temas del par y aplicar
   Holm sobre 12 contrastes.

Un p ajustado ≤ 0,05 indica que la división era más débil que en 2019 en ambos temas.
No superarlo no demuestra que fuera igual. Informar la diferencia y el intervalo
del 95 % de los recortes.

## Lectura prevista

Se decide con `inland` e `international`. El otro par es descriptivo.

| Partición de 2019 | Partición del propio año | Fuerza frente a 2019 recortado | Lectura |
|---|---|---|---|
| Predice | Predice | Sin diferencia detectable | División anterior a 2019, con los mismos bandos |
| Predice | Predice | Menor | Mismos bandos, división que se intensifica |
| No predice | Predice | Cualquiera | Había otra división: reorganización |
| No predice | No predice | Menor | Compatible con emergencia posterior |
| Otro caso, o falta cobertura | | | Indeterminado |

"Predice" significa cumplir las tres condiciones. Para la partición del propio año se
aplican con su nulo, sus tasas y Holm aparte sobre 12 contrastes. Hablar de emergencia o
de reorganización exige además que los años anteriores al cambio den la misma lectura.
Un único año distinto se informa como excepción.

## Plan original de confirmación · abril–diciembre de 2022

La prueba de persistencia termina en enero–marzo de 2022. El plan original
reservaba los tres trimestres siguientes hasta que se escribieran sus resultados.

| 2022 | T2 | T3 | T4 |
|---|---:|---:|---:|
| Personas en común con enero–marzo de 2019 | 515 | 486 | 578 |
| Comentarios, `inland` | 17.349 | 15.080 | 25.179 |
| Comentarios, `international` | 21.149 | 21.280 | 26.848 |

Aplicar la partición de 2019 sin cambios a `inland` e `international`, con las tres
condiciones y Holm sobre tres contrastes. La predicción es que se repita el resultado
de enero–marzo de 2022: si aquel superó el criterio, lo harán los tres, y si no, ninguno.
Cualquier otro resultado se informa como no confirmado.

## Límites conocidos de antemano

- Las personas en común llevan hasta seis años activas en el foro. El resultado no
  describe a quienes se fueron ni a quienes llegaron.
- Los datos se recogieron en 2021 y 2022. Las cuentas borradas antes aparecen sin
  identificador y faltan en los paneles antiguos.
- Los votos no tienen fecha. Se asignan al mes del archivo de su comentario, y un voto
  pudo emitirse más tarde.
- Los años comparten personas y no son réplicas independientes.
- Las redacciones cambian. Un mismo tema puede cubrir asuntos distintos en 2013 y 2019.

## Ejecución prevista al redactar el protocolo

La confirmación se abrió el 24 de diciembre de 2026 y [se cumplió](derstandard-2022.md).
El plan preveía reutilizar `scripts/derstandard_persistence.py` para la pregunta 1
y la confirmación cambiando los trimestres evaluados. En ese momento faltaba
programar el control con autores nuevos y el recorte de cobertura. Cualquier
cambio posterior a este texto se anotará con su fecha y su motivo.

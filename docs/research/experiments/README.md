# Experimentos · Chile y comparación internacional

Los estudios son exploratorios. Los cuatro primeros usan la red pública de la tesis. El quinto incorpora la ONU, el Parlamento Europeo y redes sintéticas.
La réplica completa con temas abiertos y validados de Chile v5 sigue pendiente.

| Experimento | Pregunta | Hallazgo | Datos |
|---|---|---|---|
| [01 · Capacidad predictiva temporal](../c2-pilot.md) | ¿Qué proporción de acuerdos y conflictos pronosticados se observa en parejas inéditas? | La precisión de ambos signos supera a la referencia en cinco de seis escenarios. Los acuerdos quedan por debajo del 50 % en los seis. | [Precisión](../c2-precision.csv) · [Acierto balanceado](../c2-public.csv) |
| [01b · Precisión por signo](01-precision.md) | ¿Podemos equilibrar la precisión de acuerdos y conflictos? | En Birdwatch llega al 77,2 % y 77,6 % con cobertura del 3,6 %. En Chile la mejora en seguridad es incierta. | [CSV](01-precision.csv) |
| [01c · DerStandard](01c-derstandard/README.md) | ¿Se reproduce fuera de Birdwatch y con más cobertura? | Cobertura del 69 % de las parejas inéditas. Acuerdos sobre 87 %, conflictos 57 %: no llega al 70 % en ambos sin abstención. El eje aporta poco sobre los vecinos comunes. | Informe pendiente · [CSV](01c-derstandard/metrics.csv) |
| [02 · Parejas comunes](../c2-matched.md) | ¿Mejora el eje más reciente? | Cubre más parejas, sin ventaja robusta en las mismas parejas. | [CSV](../c2-matched.csv) |
| [03 · Transferencia temática](03.md) | ¿Los temas comparten una división? | El acierto supera la media aleatorizada en los tres bloques. Sigue abierta la posibilidad de varios ejes. | [Figura](03-transfer.png) · [CSV](03-summary.csv) |
| [04 · Actores elegibles fijos](04.md) | ¿Se sostiene la transferencia con el mismo panel por origen? | Cuatro cruces son comparables. Hay señal en los dos últimos bloques, sin evidencia concluyente de un máximo temporal. | [CSV](04-summary.csv) · [Calidad](04-quality.md) · [Simulaciones](04-noise.md) |
| [05 · Temas y comunidades con neutrales](05/README.md) | ¿Separar por temas mejora el pronóstico? | La red global supera en promedio a la variante temática seleccionada en ambas pruebas temporales. | [Temas](05/summary.csv) · [Comunidades](05/communities.csv) |
| [06 · Temas como capas](06-layers/README.md) | ¿La división de unos temas predice los demás? | Ensayo rápido en cinco datasets. Los temas son intercambiables en Chile, con temas sin validar, y separados en la ONU. En DerStandard se alinean desde 2016. XGBoost y las redes no superan con claridad a la regresión logística. | [CSV](06-layers/) |
| [07 · Validación de Chile v5](07-chile-validation/README.md) | ¿Son confiables los temas y signos? | Según lectores modelo, los temas del titular aciertan el 62 % y los signos se invierten en 4 de 240 casos. El error de temas no explica la integración observada. Falta la lectura con personas. | [Calidad](07-chile-validation/quality.csv) · [Simulación](07-chile-validation/integration-simulated.csv) |
| [08 · Votos tempranos](08-early-votes/README.md) | ¿Cuándo se sabe qué división activa un asunto nuevo? | **Confirmado en una legislatura reservada** del Parlamento Europeo: 10 votos al azar detectan si el asunto corta el eje principal (AUC 0,90). El grupo político lo detecta igual de bien que los ejes. El texto solo ayuda con asuntos repetidos. | [Protocolo](08-early-votes/protocol.md) · [CSV](08-early-votes/confirm-tests.csv) |
| [09 · Alcance del clivaje](09-reach/README.md) | ¿Anticipa una división global las relaciones entre desconocidos, y gana donde se acaba lo local? | **No pasa sus reglas**, tampoco en Chile con los intervalos corregidos. Con caminos de cinco pasos se acierta casi lo mismo que con toda la red. Los bandos coinciden en gran parte con los grupos políticos y casi no agregan nada a quien ya los conoce. Exploratorio: en DerStandard el acierto entre desconocidos salta en septiembre de 2015, más en quienes ya tenían un bando claro, y baja desde 2019. El alza ya estaba publicada. | [Protocolo](09-reach/protocol.md) · [CSV por años](09-reach/derstandard-years.csv) · [Fechas](09-reach/change.csv) |
| [10 · Polarización y bandos](10-divides/README.md) | Cuando cambia la polarización, ¿cambian también los bandos? | Exploratorio. En el Senado de EE. UU., poco: en 25 de 99 pasos la intensidad cambia más de lo que explican el error y el vaivén de los asuntos, y queda el 90 % de la división. En el foro la respuesta sigue abierta (8 cambios, 84 %). Los bandos se pierden donde la división es débil, y con los años. Falta confirmarlo en la Cámara de Representantes, sin abrir. | [Protocolo](10-divides/protocol.md) · [Resumen](10-divides/summary.csv) · [Distancias](10-divides/distances.csv) |

## Cómo documentar un experimento

1. **Issue e hipótesis.** Formular una pregunta verificable y definir qué
   resultado la debilitaría. En el [experimento 01](../c2-pilot.md), la
   pregunta es si el eje pasado anticipa el signo de parejas inéditas.
2. **Protocolo.** Antes de evaluar, fijar la unidad, el periodo, las exclusiones,
   los modelos de referencia, la métrica principal y el criterio de decisión.
   Explicar cómo se evita usar información futura. Identificar cualquier
   métrica añadida después de ver los resultados.
3. **Implementación y pruebas.** Registrar fuente y versión, código, comandos
   y semillas. Probar la separación temporal, los empates, las clases sin
   pronósticos y los actores sin datos suficientes.
4. **Resultados.** En cada prueba de predicción de signos, dar la precisión
   de acuerdo y de conflicto por separado, con aciertos y número de pronósticos.
   Mostrar además cuántos casos reales de cada signo se detectaron, frecuencia
   por signo, acierto balanceado, cobertura e incertidumbre. Comparar modelos
   en las mismas parejas y declarar cuándo una métrica no es evaluable.
   Para otros objetivos, definir explícitamente qué cuenta como acierto.
5. **PR, revisión científica y cierre.** Enlazar el informe y los agregados
   reproducibles con la issue. Verificar denominadores, cobertura, controles
   y límites antes de cerrar. Registrar también resultados negativos o
   insuficientes y la decisión sobre el siguiente contraste.

## Experimentos pendientes

La tabla agrupa las doce líneas de trabajo de la revisión. Cada enlace lleva
a la issue que mantiene el estado, las dependencias y los criterios de cierre.
El orden indica la prioridad de esta agenda. Algunas líneas comparten tareas.

| Prioridad | Pregunta o entrega | Seguimiento en GitHub |
|---|---|---|
| Alta | ¿El eje mejora el pronóstico por coalición sobre las mismas parejas? | [#39 Coaliciones](https://github.com/bpalas/signed-networks-cleavages/issues/39) · [#29 Referencias y nulos](https://github.com/bpalas/signed-networks-cleavages/issues/29) |
| Alta | ¿Qué errores de actores, relaciones y signos afectan a Chile v5? | [#46 Validación independiente](https://github.com/bpalas/signed-networks-cleavages/issues/46) · [#19 Auditoría](https://github.com/bpalas/signed-networks-cleavages/issues/19) · [#23 Lectura ciega](https://github.com/bpalas/signed-networks-cleavages/issues/23) |
| Alta | ¿Qué método produce temas interpretables, estables y comparables? | [#38 Fuente temática](https://github.com/bpalas/signed-networks-cleavages/issues/38) · [#21 Embeddings](https://github.com/bpalas/signed-networks-cleavages/issues/21) · [#22 Agrupamiento](https://github.com/bpalas/signed-networks-cleavages/issues/22) · [#20 Métricas](https://github.com/bpalas/signed-networks-cleavages/issues/20) |
| Alta | ¿Un eje entrenado sin dos temas anticipa ambos debates? | [#31 Transferencia C1](https://github.com/bpalas/signed-networks-cleavages/issues/31) · [#25 Fijar capas](https://github.com/bpalas/signed-networks-cleavages/issues/25) |
| Alta | ¿El eje anterior anticipa relaciones nuevas en temas validados? | [#32 Persistencia C2](https://github.com/bpalas/signed-networks-cleavages/issues/32) · [#28 Calibración](https://github.com/bpalas/signed-networks-cleavages/issues/28) |
| Alta | ¿Cuándo emerge o se fragmenta la división en Chile? | [#47 Detección temporal](https://github.com/bpalas/signed-networks-cleavages/issues/47) · [#30 Simulación](https://github.com/bpalas/signed-networks-cleavages/issues/30) |
| Media | ¿Con qué niveles de ruido y cobertura se pueden distinguir los escenarios? | [#30 Potencia y falsos positivos](https://github.com/bpalas/signed-networks-cleavages/issues/30) · [#27 Reglas de evidencia](https://github.com/bpalas/signed-networks-cleavages/issues/27) |
| Media | ¿Combinar el eje global con los ejes temáticos mejora la predicción? | [#48 Modelos híbridos](https://github.com/bpalas/signed-networks-cleavages/issues/48) |
| Media | ¿Qué método detecta neutrales y cuánto sacrifica en cobertura? | [#49 Comunidades con neutrales](https://github.com/bpalas/signed-networks-cleavages/issues/49) |
| Media | ¿El resultado se reproduce en un dominio y periodos independientes? | [#33 Generalización externa](https://github.com/bpalas/signed-networks-cleavages/issues/33) |
| Posterior | Comparar Julia, Rust, C++ y Python con Numba a igualdad de resultados. | [signed-kernels-bench#1 Rendimiento de Cl1](https://github.com/bpalas/signed-kernels-bench/issues/1) |
| Posterior | Vincular las afirmaciones del manuscrito con pruebas reproducibles. | [#34 Manuscrito y reproducibilidad](https://github.com/bpalas/signed-networks-cleavages/issues/34) |

### Por dónde empezar

- **[Frente A · Temas](https://github.com/bpalas/signed-networks-cleavages/issues/16).** Revisar la [auditoría](https://github.com/bpalas/signed-networks-cleavages/pull/40),
  decidir la fuente de las capas antes de ampliar el barrido de modelos y
  preparar el muestreo para la revisión independiente. Comprobar la
  [cobertura y los actores comunes](https://github.com/bpalas/signed-networks-cleavages/issues/24) antes de fijar las capas.
- **[Frente B · Clivajes](https://github.com/bpalas/signed-networks-cleavages/issues/17).** Construir en paralelo la tabla
  histórica de coaliciones sin mirar los bandos estimados. Contrastar el
  [piloto temporal](https://github.com/bpalas/signed-networks-cleavages/pull/12) y las calibraciones [por semanas](https://github.com/bpalas/signed-networks-cleavages/pull/41)
  y [con bandos fijos](https://github.com/bpalas/signed-networks-cleavages/pull/43) antes de interpretar fechas de cambio.

Las PR enlazadas son trabajos relacionados. Sus resultados no se incluyen en
los CSV de este registro. Registrar antes de cada prueba la muestra, la
métrica y el control. Conservar los resultados negativos y distinguir los
análisis previstos de las exploraciones posteriores.

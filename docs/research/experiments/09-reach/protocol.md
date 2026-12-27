# 09 · Protocolo

## Primer diseño: ocultar votos al azar

Escritas el 25 de diciembre de 2026. Las hipótesis salieron de un ensayo en Chile, así que Chile es el
**descubrimiento** y no cuenta como confirmación. Los votos de los otros dominios ya se usaron en
ensayos anteriores, pero nunca con esta pregunta. Sigue siendo un ensayo rápido.

**Idea.** En las votaciones casi todos coinciden con casi todos. Para crear parejas sin historia ni
vecinos se **ocultan votos del entrenamiento** y se predice la ventana siguiente completa.

| Dominio | Ventanas | Actores | Papel |
|---|---|---|---|
| ONU | quinquenios, 1980–2019 | países | prueba |
| Parlamento Europeo | años, 2019–junio de 2024 | eurodiputados | prueba |
| DerStandard | primer semestre → segundo, 2013–2022 | 1.000 más activos | prueba |
| MovieLens | quintos de películas al azar | 1.000 más activos | control sin política |

- **Tema nuevo.** Para cada tema se entrena solo con los demás y se predice ese tema en la ventana
  siguiente.
- **Ocultar.** Cada voto se conserva al azar con la misma probabilidad. Se elige sin mirar signos para
  que una pareja tenga en promedio 0,5, 1, 2, 5 o 15 vecinos comunes. Varios sorteos por nivel.
- **Pareja nueva.** Sin ningún voto común entre los conservados. En la realidad sí pudieron coincidir.
- **Signo.** El de la mayoría de sus votos comunes en la prueba. Al entrenar se resta el acuerdo medio.
- **Predictores**, todos con los mismos votos: tendencia de cada actor, vecinos comunes (caminos de dos
  pasos), caminos de tres pasos y eje global (primer vector propio regularizado).
- **Medida.** AUC por ventana, tema y sorteo, ponderado por casos de cada signo. Intervalo del 95 %
  remuestreando actores. Se piden 10 parejas de cada signo por celda.

**Decisión por dominio**

| Hipótesis | Se cumple si |
|---|---|
| **H1 · Alcance** | Sin vecinos comunes, el eje supera a la tendencia y el intervalo queda sobre cero |
| **H2 · Cruce** | Se cumple H1 y, con 10 o más vecinos, los vecinos comunes superan al eje con intervalo sobre cero |
| **H2 estricta** | Lo mismo, y sin vecinos el eje supera además a los caminos de tres pasos |
| **H3 · Origen** | Solo se mide, en Europa: cuánto suma el eje a un modelo con el grupo político |

La versión simple de H2 es fácil en el lado lejano: sin vecinos comunes, ese predictor vale 0,50 por
construcción. Por eso se informa también la estricta.

**Lectura general.** La idea sigue si H1 y H2 se cumplen en al menos dos de los tres dominios de
prueba. Si MovieLens da lo mismo, el alcance no es propio del conflicto político.

## Segundo diseño: núcleo y periferia

Escrito el 25 de diciembre de 2026, **después** de ver el primer diseño en la ONU, MovieLens y Chile, y
**antes** de ver el Parlamento Europeo y DerStandard. En la ONU H1 no se cumplió.

**Motivo.** Ocultar votos al azar empobrece toda la red, también la estimación del eje. Con todos los
votos, el eje supera a la tendencia en la ONU ([ensayo 06](../06-layers/README.md)). La pregunta es otra:
si una división ya conocida alcanza a actores de los que se sabe muy poco. En Chile hay un núcleo muy
observado y una periferia casi desconocida. El primer diseño no crea esa situación. Su veredicto se
mantiene y se informa igual.

- **Núcleo.** La mitad del panel, al azar. Conserva todas sus votaciones, salvo las del tema de prueba.
- **Periferia.** La otra mitad. De cada actor se observan solo `d` relaciones con actores del núcleo
  elegidos al azar. Una relación es si coincidieron o no en **una** votación común, también al azar.
- **Relaciones observadas.** `d` es la raíz de λ por el tamaño del núcleo, para que dos actores
  periféricos tengan en promedio λ = 0,25, 1, 4 o 15 vecinos comunes.
- **Evaluación.** Solo parejas de la periferia. Ninguna se ha visto antes, por construcción.
- **Matriz.** Cada relación observada cuenta una vez: el acuerdo medio de la pareja menos el acuerdo
  medio del núcleo.

Ventanas, temas fuera, predictores, medida, intervalos y reglas de decisión son los del primer diseño.
La lectura general también: H1 y H2 en al menos dos de los tres dominios de prueba.

**Cómo se leerán juntos.** Si solo se cumple en el segundo, el alcance exige un núcleo bien observado. Si
no se cumple en ninguno, la idea queda como un resultado de Chile. En la ONU este diseño es exploratorio,
porque se pensó a partir de su resultado.

## Enmienda, posterior a los resultados

Agregada el 25 de diciembre de 2026 a las 23:01 y corregida a las 23:31, tras una segunda revisión. La
corrección precisa qué parejas de Chile entran en H3b y anota los análisis agregados al final. No cambia
ninguna regla. Las reglas de arriba quedan como estaban y su veredicto se informa igual. Lo que sigue se
informa aparte.

**Qué se había visto.** Todo. La pidió otro hilo de trabajo hacia las 18:40, a partir de una observación
del equipo sobre los caminos de tres pasos. Los resultados de los dos diseños ya estaban abiertos, también
los de la ONU y Europa. Según ese hilo, él escribió la regla sin haber abierto el de la ONU, guardado a las
18:08:39. Para este experimento la enmienda es posterior a los datos.

**H1 más exigente.** Sin vecinos comunes, el eje debe superar a la tendencia **y también a los caminos de
tres pasos**, con los dos intervalos sobre cero. Un camino de tres pasos llega a parejas sin vecinos
comunes, así que es un rival más duro que la tendencia sola. La comparación ya estaba en la H2 estricta. Lo
nuevo es exigirla también en H1. El cambio solo endurece la regla: nada que antes fallara puede cumplirse
ahora.

**H3 son dos preguntas distintas.** Las dos solo se miden.

| Pregunta | Qué se mide |
|---|---|
| **H3a · Coincidencia.** ¿Los bandos coinciden con los grupos políticos? | Parte de las personas que está en el bando donde está la mayoría de su grupo, contra grupos barajados |
| **H3b · Aporte.** Si ya se conoce el grupo, ¿los bandos mejoran el pronóstico? | Lo que suma el eje a un modelo con las tendencias y el grupo político. Es la H3 original |

Pueden tener respuestas opuestas. Si los bandos copian a los grupos, H3a da alto y H3b da cero.

### Correcciones de una revisión independiente

Un agente volvió a programar los dos diseños solo con este protocolo y otro auditó el código. Encontraron
dos errores y varias reglas que el código aplicaba y aquí faltaban.

**Intervalos demasiado estrechos.** Al remuestrear actores, cada celda de ventana, tema y sorteo conservaba
su peso original. Ese peso también depende de los actores, sobre todo cuando pocos concentran los
conflictos, así que ahora se recalcula en cada remuestreo. Las estimaciones no cambian. **Chile deja de
cumplir H1 y H2.** Ningún otro veredicto cambia.

**H3b no podía ver nada en Chile.** El modelo ponía en una misma escala a los desconocidos y a las parejas
con muchos vecinos. Junto a ellas, las puntuaciones de los desconocidos son diminutas: ni un eje que
acertara siempre habría sumado más de 0,2 puntos. Ahora cada tramo de vecinos se ajusta por separado y se
informa cuánto sumaría ese eje perfecto. En Chile solo entran las parejas en que se conoce el polo de ambos,
el 71 %. Entre desconocidos quedan 43, muy pocas, así que allí H3b se lee en todas las parejas sin historia.

**Reglas que faltaban.**

- Solo se evalúan parejas en las que cada actor conserva al menos una relación. Se descartan los empates.
- Se usan como máximo 4.000 parejas por celda y tramo en el primer diseño y 2.000 en el segundo, al azar.
- Los caminos se dividen por la fuerza de los dos extremos. El eje usa además un término regularizador.
- El intervalo usa 200 remuestreos con pesos exponenciales por actor.

**Análisis agregados después de ver los resultados.** Son tres, todos exploratorios, y ninguno cambia el
veredicto: la [comparación por distancia](README.md) con una misma matriz, lo que suma el eje a la tendencia
de cada actor, y el cambio de DerStandard por años, por meses, con las mismas personas y según quién lo hace.

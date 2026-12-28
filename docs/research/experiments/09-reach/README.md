# 09 · ¿Hasta dónde llega la memoria de un clivaje?

> **Resultado.** La idea no pasa sus reglas. Esperábamos que lo local ganara de cerca y el eje global de
> lejos. Ese cruce no se cumple en ningún dominio de prueba y, con los intervalos corregidos, tampoco en
> Chile. A casi todos los desconocidos los une un camino de tres pasos, y con cinco pasos se acierta casi lo
> mismo que mirando toda la red. Queda una pista en DerStandard: el acierto entre desconocidos salta en
> septiembre de 2015, más en quienes ya tenían un bando claro, y baja desde 2019.

Las reglas, los dos diseños y una enmienda posterior a los resultados están en el [protocolo](protocol.md).
En ambos diseños se predice la ventana siguiente en un tema que no se usó para entrenar, y solo en parejas
sin historia.

- **Votos ocultos.** Se esconden votos al azar en toda la red.
- **Núcleo y periferia.** La mitad de los actores se observa bien. De los demás solo se conocen unas pocas
  coincidencias con ese núcleo, y se predice entre ellos. Se diseñó después de ver fallar la ONU. El cálculo
  de Europa ya había terminado, pero su resultado no se había abierto.

## 1 · Veredicto

Diferencias de AUC en puntos, con intervalo del 95 % entre actores. Los corchetes dicen en cuántas ventanas
gana el primero. En negrita, lo que cumple la regla.

| Dominio | Eje − tendencia, sin vecinos comunes (H1) | | Local − eje, con 10 o más (H2) | |
|---|---:|---:|---:|---:|
| | Votos ocultos | Núcleo | Votos ocultos | Núcleo |
| ONU | −6,3 (−10,5 a −2,0) [0 de 7] | −2,2 (−6,8 a 2,6) [1 de 7] | −4,5 (−5,9 a −3,0) [0 de 7] | −9,0 (−10,0 a −7,8) [0 de 7] |
| Parlamento Europeo | −2,0 (−2,7 a −1,1) [0 de 5] | **+1,3 (0,5 a 2,3)** [4 de 5] | −5,9 (−6,4 a −5,4) [0 de 5] | −11,7 (−12,2 a −11,1) [0 de 5] |
| DerStandard | **+2,0 (0,7 a 3,2)** [7 de 10] | **+3,5 (2,2 a 4,7)** [6 de 10] | −0,1 (−0,9 a 0,7) [4 de 10] | −6,9 (−7,5 a −6,2) [0 de 10] |
| MovieLens, control | −3,4 (−4,0 a −2,8) [0 de 4] | −2,3 (−3,1 a −1,6) [0 de 4] | −4,3 (−4,9 a −3,6) [0 de 4] | −11,9 (−13,0 a −10,8) [0 de 4] |
| Chile, descubrimiento | +20,4 (−2,4 a 36,0) [1 de 2] | – | +2,8 (−0,1 a 6,3) [4 de 5] | – |

La regla pedía H1 y H2 en al menos dos de los tres dominios de prueba. **No se cumplen juntas en ninguno**,
con ningún diseño.

- **Chile tampoco las cumple.** La primera versión de esta nota decía que sí, porque los intervalos eran
  demasiado estrechos. Además, su +20,4 sale de 227 parejas en dos ventanas, y una de ellas va al revés.
- **La ventaja de H1 no es estable en el tiempo.** El intervalo entre ventanas incluye el cero en Europa
  (núcleo, −1,7 a 4,3) y en DerStandard (votos ocultos, −5,2 a 9,1; núcleo, −2,7 a 9,6).
- **No depende de cómo se mida.** Si cada relación cuenta solo por su signo y no por su magnitud, tampoco se
  cumplen H1 y H2 juntas en ningún dominio.

## 2 · Un rival más duro: tres pasos

Un camino de tres pasos también llega a parejas sin vecinos comunes. La H1 más exigente pide que el eje
supere además a ese rival. Es una [enmienda](protocol.md#enmienda-posterior-a-los-resultados) del 25 de
diciembre, escrita **después de ver todos los resultados**.

| Dominio | Eje − tres pasos, sin vecinos comunes | | ¿Cumple la H1 más exigente? |
|---|---:|---:|---|
| | Votos ocultos | Núcleo | |
| ONU | −1,1 (−2,5 a 0,2) [2 de 7] | +0,5 (−0,1 a 0,9) [6 de 7] | no |
| Parlamento Europeo | **+3,8 (3,4 a 4,1)** [5 de 5] | 0,0 (−0,2 a 0,2) [4 de 5] | no |
| DerStandard | **+2,5 (2,0 a 2,9)** [7 de 10] | −2,5 (−2,9 a −2,1) [0 de 10] | sí, con votos ocultos |
| MovieLens, control | **+1,5 (1,1 a 1,9)** [4 de 4] | **+1,1 (0,7 a 1,5)** [4 de 4] | no |
| Chile, descubrimiento | +4,6 (−6,0 a 18,7) [2 de 2] | – | no |

El único caso que cumple es frágil. El intervalo entre ventanas incluye el cero (−1,1 a 6,0). Con caminos de
cinco pasos se acierta 1,2 puntos más que con el eje. Si cada relación cuenta solo por su signo, en
DerStandard el eje pierde contra la tendencia (−3,2) y contra los tres pasos (−7,3). Con esa medida pasa, en
cambio, Europa con votos ocultos. **Ningún dominio pasa con las dos medidas.**

**La tesis no se sostiene como está escrita.** Decía que lo local necesita conocidos en común y que lo
global alcanza a los desconocidos.

- **Tres pasos ya llegan a casi todos.** Unen al 86–95 % de esas parejas con votos ocultos y a todas con un
  núcleo bien observado.
- **Con cinco pasos se acierta casi lo mismo que con el eje.** La diferencia va de 0,9 puntos en contra en
  Europa a 2,7 a favor en DerStandard, con una misma matriz para todas las distancias ([CSV](steps.csv)). No
  es propio de la política: en las películas ocurre igual. Este cálculo se agregó después de ver los
  resultados.
- **Alargar los caminos es acercarse al eje.** Sin la parte que coincide con él, y con un núcleo bien
  observado, los tres pasos aciertan casi como el azar en la ONU, Europa y las películas (0,46 a 0,54). En
  DerStandard queda algo, 0,61. Con votos ocultos en DerStandard no queda nada (0,51), y en Europa lo que
  queda apunta al revés (0,38).

## 3 · ¿Los bandos son los grupos políticos?

**¿Coinciden? En gran parte.** Personas que están en el bando de la mayoría de su grupo:

| | Personas | Coinciden | Si se barajan los grupos | Bando menor |
|---|---:|---:|---:|---|
| Parlamento Europeo, 2019 | 693 | 83 % | 63 % | ECR, PPE, ID |
| Parlamento Europeo, 2020 | 727 | 97 % | 87 % | ID |
| Parlamento Europeo, 2021 | 674 | 96 % | 86 % | ID |
| Parlamento Europeo, 2022 | 685 | 96 % | 82 % | ECR, ID |
| Parlamento Europeo, 2023 | 673 | 94 % | 85 % | ID |
| Chile, polo político, 2014–2017 | 365 | 85 % | 54 % | derecha |
| Chile, polo político, 2018–2021 | 425 | 84 % | 56 % | derecha |
| Chile, polo político, 2022–2025 | 456 | 83 % | 56 % | izquierda |

En Europa la división cambia. En 2019 la derecha queda de un lado. Desde 2020 es sobre todo ID contra el
resto.

**¿Mejoran el pronóstico si ya se conoce el grupo? Casi nada en Europa.** A un modelo con las tendencias y
el grupo político el eje le suma +0,2 (0,2 a 0,3) puntos entre desconocidos con el diseño de núcleo, de 14
posibles, y 0,0 (0,0 a 0,1) con votos ocultos, de 17 posibles. En Chile solo entran las parejas en que se
conoce el polo de ambos, el 71 %. Entre desconocidos quedan 43, muy pocas para medir. En todas las parejas
sin historia, el eje suma +11,9 (7,7 a 15,7) a las tendencias y nada si ya se conoce el polo: 0,0 (−0,8 a
0,6).

## 4 · Qué suma el eje a la tendencia

Exploratorio. Diseño de núcleo, parejas sin vecinos comunes. Puntos de AUC que agrega el eje a un modelo
logístico ajustado con ventanas anteriores.

| El modelo ya conoce | DerStandard | Parlamento Europeo | ONU | MovieLens |
|---|---:|---:|---:|---:|
| La tendencia de cada actor | +7,4 (6,5 a 8,2) | +2,7 (2,3 a 3,1) | +2,2 (1,4 a 3,0) | +0,8 (0,4 a 1,1) |
| Tendencias y caminos de hasta tres pasos | +0,2 (0,2 a 0,3) | +0,1 (0,0 a 0,1) | +0,1 (0,0 a 0,3) | +0,3 (0,1 a 0,6) |
| Tendencias y grupo político | sin dato | +0,2 (0,2 a 0,3) | sin dato | no aplica |

**Importa con quién coincidió un desconocido**, no solo cuánto coincide. Pasa en todas las ventanas y se
nota más en los tres dominios políticos que en las películas. Pero los caminos de tres pasos ya lo recogen.

## 5 · DerStandard: el acierto del eje sube y baja

Exploratorio, decidido después de ver los resultados. Diseño de núcleo, parejas sin vecinos comunes. Cada
año se aprende en el primer semestre y se predice el segundo. AUC con la **misma cantidad de votos comunes
en todos los años**:

| | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Eje | 0,63 | 0,60 | 0,62 | 0,80 | 0,79 | 0,82 | 0,77 | 0,68 | 0,67 | 0,65 |
| Caminos de tres pasos | 0,66 | 0,65 | 0,68 | 0,80 | 0,78 | 0,82 | 0,78 | 0,70 | 0,70 | 0,67 |
| Tendencia de cada persona | 0,67 | 0,67 | 0,67 | 0,69 | 0,68 | 0,66 | 0,67 | 0,66 | 0,66 | 0,66 |

Hasta 2015 acierta más la tendencia de cada persona. Entre 2016 y 2019 acierta más el eje. Desde 2020
empatan. **El cambio no es propio del eje:** los caminos de tres pasos suben y bajan igual, y casi todos los
años aciertan algo más.

- **El salto cae en septiembre de 2015.** Mes a mes, con las mil personas más activas de cada mes, el AUC
  sube 17 puntos (10 a 22). Al remuestrear personas y temas, la fecha queda entre agosto y septiembre de
  2015. La baja es más difusa: 11 puntos (8 a 13) hacia octubre de 2019, con fechas entre junio de 2019 y
  enero de 2020.
- **También salta entre las mismas personas, pero menos.** Con un mismo panel de mil personas desde
  septiembre de 2014 hasta agosto de 2016, sube 10 puntos (5 a 14), también en septiembre de 2015. Con uno
  de octubre de 2018 a septiembre de 2020, baja 6 puntos (5 a 8). El resto puede ser gente que entra y sale,
  o que estos paneles votan menos.
- **El salto es mayor cuanto más claro era ya el bando.** En ese panel fijo, 311 personas ya coincidían
  antes del salto en más del 95 % con alguna otra, en comentarios divididos. Formaban dos bandos parejos, de
  156 y 155, que coincidían en el 76 % por dentro y en el 23 % entre sí. Con un solo eje aprendido con
  todas, el acierto sube 17 puntos (10 a 22) entre dos de ellas, 12 puntos (6 a 15) si solo hay una y 7
  puntos (2 a 10) si no hay ninguna ([CSV](sides.csv)).
- **Pasa lo mismo con otra definición de bando claro**: las 311 personas que más coinciden con un lado y
  menos con el otro. Entre dos de ellas sube 24 puntos (17 a 28), con una sola 12 puntos (7 a 14) y sin
  ninguna 4 puntos (−4 a 7). Votan parecido a las demás, así que no se explica por tener más datos.
- **No parecen cuentas duplicadas, ni son solo las más activas.** Cada pareja que vota casi igual comparte
  cerca del 1 % de los comentarios, y a lo sumo el 9 %. Sin esas 311 el salto casi no se ve, 1 punto (−3 a
  4), en parte porque el eje se estima peor. En cambio, sin las 311 que más votan sube 9 puntos (3 a 12), y
  sin 311 al azar, 12 puntos (7 a 15).
- **Después sigue subiendo, poco a poco.** Entre las mil personas activas los diez años, y aprendiendo
  siempre en el semestre anterior, se acierta 0,61 a fines de 2015, 0,66 a inicios de 2016 y 0,74 a fines de
  2018. Luego baja, hasta 0,65 a fines de 2022.
- **Desde fines de 2015 es casi la misma división.** Hasta inicios de 2021, las posiciones de esas personas
  tienen una correlación de 0,86 a 0,97 con las de 2018. Si la división fuera idéntica, el ruido la dejaría
  entre 0,94 y 0,96. En 2013 es menor: 0,71, cuando sería 0,91. En 2014 hay demasiado ruido para saberlo.
- **En 2022 se aleja y vuelve a acercarse** (0,74 y 0,82). La
  [prueba de persistencia](../../derstandard-persistence.md) vio ese cambio desde octubre de 2021. La
  confirmación con datos reservados muestra que no dura (`docs/research/derstandard-2022.md`, rama
  `research/derstandard-2022`).
- **Aparece en cinco de los seis temas.** En deportes casi no se nota: entre 0,57 y 0,61 antes de 2016 y
  entre 0,59 y 0,66 desde entonces.
- **También en parejas que de verdad no coincidieron ese semestre.** Sin ocultar nada, con las 3.000
  personas más activas de cada semestre y solo en parejas sin ningún comentario en común, en ningún
  artículo, el eje acierta entre 0,60 y 0,66 hasta fines de 2015, 0,72 a inicios de 2016, 0,78 a fines de
  2018 y 0,64 a fines de 2022. Estas parejas sí tienen vecinos comunes.
- **No es la cantidad de votos**, que se igualó en la tabla. La tendencia de cada persona casi no se mueve.
- **No sabemos si la división se hizo más fuerte o si más temas pasaron a compartirla.** El acierto sube en
  los dos casos. El [ensayo 06](../06-layers/README.md) apunta a lo segundo. La tabla por asuntos de la rama
  `research/derstandard-2022` apunta a las dos cosas: en nueve asuntos nacionales, los bandos propios de
  cada uno aciertan 9 (6 a 13) puntos más desde fines de 2015 y los bandos generales 17 (14 a 19) más. En
  nueve internacionales sube menos: 3 (−1 a 7) y 5 (0 a 10). Es una cuenta rápida, sin script en el
  repositorio.

Usa los mismos votos que el [ensayo 06](../06-layers/README.md), así que **no lo confirma de forma
independiente**. El [protocolo sobre 2013–2018](../../derstandard-history.md), todavía sin ejecutar,
pregunta casi lo mismo. Quien lo ejecute debe declarar que estos resultados ya se vieron.

## 6 · Comprobaciones

Veintiséis pruebas con datos simulados, donde se conoce la respuesta. Si cada actor coincide más o menos con
cualquiera, el eje suma menos de 0,5 puntos. Con dos bandos suma más de 10.

**Revisión independiente.** Cuatro agentes revisaron los cálculos. El límite de uso cortó a tres antes de su
informe final, así que lo que sigue se leyó de sus cálculos. Sus scripts no están en el repositorio.

- Uno volvió a programar los dos diseños solo con el protocolo, sin ver el código ni los resultados. Llegó a
  las mismas conclusiones, con diferencias de hasta 1,4 puntos, y encontró el error de los intervalos.
- Otro alteró los datos de prueba para ver si algo de ellos llegaba al entrenamiento. Nada cambió. También
  encontró que la prueba de H3 en Chile no podía detectar nada. Ambos errores están corregidos y anotados en
  la enmienda.
- Otro buscó explicaciones alternativas al cambio de DerStandard: más evidencia, mezcla de temas, personas
  muy activas, comentarios con muchos votos, otros autores, artículos sobre refugiados y extrema derecha.
  Con ninguna desaparece. Tampoco al quitar a las cien personas que más votan en los mismos comentarios que
  otra, que es donde se verían cuentas coordinadas. No aparece si solo se usan artículos poco políticos.

**La objeción más seria.** Ese revisor vio que el alza de 2015 a 2016 baja de 19 a 5 puntos al quitar a
quienes votan casi igual que otra persona, cerca de la mitad del panel. La sección 5 lo repite con código
propio y eligiendo a esas personas solo con datos anteriores al salto. Parecen dos bandos que ya existían,
más que cuentas duplicadas. Con el eje de todos, el salto aparece también en el resto, aunque más chico.

**Segunda revisión.** Tres agentes leyeron después la nota, el código y las tablas. Reprodujeron idénticas
seis tablas, entre ellas las de Chile, los bandos y los años de DerStandard. Uno igualó además los votos mes
a mes y el salto sigue en septiembre de 2015. Encontraron frases más fuertes que los datos y una definición
mal programada: al buscar parejas que no coincidieron solo se miraban los seis temas. Está corregido, con
seis pruebas nuevas.

**Cambios hechos después de ver resultados.** El modelo de tendencias suma, además de la suma, su distancia
y su producto. Con eso Europa bajó de 4,0 a 2,7 puntos en la sección 4. Los modelos se ajustan por separado
en cada tramo de vecinos, y los predictores con signos se agregaron para todos por igual.

## 7 · Qué ya se sabía

- **El cambio en DerStandard ya está publicado.**
  [Fraxanet et al. (2024)](https://doi.org/10.1093/pnasnexus/pgae276) muestran, con votos del mismo foro,
  que la alineación sube desde principios de 2016. En su figura 4 se ve además un nivel más bajo en 2020 y
  2021, que no comentan. Nuestra fecha, septiembre de 2015, es unos meses anterior. Puede ser compatible,
  porque su serie anota cada valor al final de una ventana de 120 días. Usan una partición fija para todos
  los años y noticias de elecciones, partidos y presidencia. Aquí se predice un período posterior, en un
  tema que no se usó y entre personas sin vecinos comunes. No encontramos otro trabajo que combine esas tres
  cosas.
- **Lo global contra lo local.** En [Chiang et al. (2014)](https://jmlr.org/papers/v15/chiang14a.html) una
  factorización de rango 40 acierta más que los métodos locales en todos los cortes de vecinos comunes. En
  la misma figura, los métodos espectrales, más parecidos a nuestro eje, quedan por debajo del mejor local.
- **Quién gana según los vecinos.** En [Leskovec et al. (2010)](https://arxiv.org/abs/1003.2429) gana la
  tendencia de cada persona con todas las parejas, y los tríos con al menos 10 vecinos comunes.
- **Lo global donde falta lo local.** Lo proponen [Javari et al. (2017)](https://arxiv.org/abs/1802.06265),
  con redes fijas.
- **Parejas sin vecinos comunes.** [Tsourakakis et al. (2017)](https://arxiv.org/abs/1709.07308) aciertan el
  66 % y el 72 % con caminos de tres pasos. En las mismas parejas, los grados aciertan cerca del 78 % y el
  80 %, leído de su figura 3. [Song y Meyer (2014)](https://arxiv.org/abs/1408.6822) proponen un modelo de
  tendencias para esos casos, sin resultado separado.

## 8 · Límites

- Los votos se ocultaron a propósito. Dos «desconocidos» pudieron coincidir en la realidad.
- Los votos ya se habían usado en ensayos anteriores, con otras preguntas. En DerStandard incluyen los
  períodos que se habían reservado, 2013–2018 y abril–diciembre de 2022, abiertos el 24 de diciembre.
- Los intervalos remuestrean actores. Valen para estas ventanas y estos temas, no para otros.
- La sección 5 es un solo foro con una sola subida. No prueba qué la causó, y es más débil entre quienes no
  tenían un bando claro.

## 9 · Reproducir

```bash
python -m scripts.reach un ep movielens chile derstandard        # votos ocultos, 17 minutos
python -m scripts.reach_core un ep movielens derstandard         # núcleo y periferia, 4 minutos
python -m scripts.reach_steps                                    # distancia con una misma matriz, 23 minutos
python -m scripts.reach_origin un-core ep-core derstandard-core movielens-core ep chile
python -m scripts.reach_camps                                    # bandos y grupos políticos
python -m scripts.reach_years                                    # años de DerStandard, 3 minutos
python -m scripts.reach_change                                   # fecha y mismas personas, unos 10 minutos
python -m scripts.reach_sides                                    # quiénes hacen el salto, un minuto
python -m pytest tests/test_reach.py
```

Conviene fijar `OPENBLAS_NUM_THREADS=1` y `OMP_NUM_THREADS=1`. Las cifras de esta nota se redondean a partir
de los CSV, que guardan cuatro decimales. Las parejas quedan en `data/interim/reach/`, fuera de Git. Aquí
solo hay agregados.

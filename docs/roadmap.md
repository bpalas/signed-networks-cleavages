# Clivajes en redes multiplex temporales con signo

> **[¿Cuándo una división política constituye un clivaje?](research/cleavage.md)**
>
> ¿Bajo qué condiciones los conflictos de distintas capas de una red se organizan alrededor de un mismo eje de división, y cómo emerge, persiste o desaparece ese eje en el tiempo?

**[Artículo principal](spec.md)** · [Afirmaciones y pruebas](paper/claims.md) · [Estado](research/status.md) · [Historial de integración](paper/integration.md)

1. [Definición estricta](paper/mathematical-properties.md). El [estudio 15A](studies/cleavage/README.md) comprueba la identidad de una partición en dos temas y dos períodos sintéticos. La [evaluación judicial](studies/turnover/README.md) revela sensibilidad a casos individuales.
2. [Geometría e identificación](paper/priorities.md). Comparar la [semejanza del estudio 14](paper/definition.md) con la identidad estricta. Los controles de potencia muestran sensibilidad al grado de solapamiento permitido. Calibrar la regla completa con recambio parcial, mezcla de ejes y decisiones encadenadas.
3. **Memoria.** [Transferencia judicial](studies/scotus/README.md) y [ONU](studies/un/README.md). Mantener la doble exclusión y la comparación de tasas. La memoria no mejoró de forma general el pronóstico de la ventaja. Esperar a la calibración antes de escoger una réplica.
4. En paralelo, preparar el [artículo de texto y datos de Chile](paper/text-and-data.md).

La [estructura de trabajo](paper/repository.md) ordena la evidencia para el manuscrito. Las secciones siguientes conservan las preguntas y propuestas históricas. El registro de afirmaciones determina la prioridad actual.

## Preguntas centrales

1. **C1 · Estructura.** ¿Cuándo dividen los distintos temas a los mismos actores
   en los mismos bandos? Evaluar si la división anticipa relaciones en temas reservados.
2. **C2 · Evolución.** ¿Cómo emerge, persiste, se reorganiza o desaparece ese eje?
   Distinguir cambios de bandos de cambios en los temas que los dividen.

El [mapa de preguntas y criterios de evidencia](research/questions.md) distingue
las preguntas centrales de las **metodológicas** (M1–M4), que permiten medir
el fenómeno, y las **exploratorias** (E1–E8), que requieren una nueva muestra.

**C1 y C2 · [Modelo de alineación continua](research/emergence.md).**
En 8.800 simulaciones separamos el límite de transferencia de la precisión
del estimador. En las votaciones de la ONU falla el decaimiento con intensidad
constante. Contrastar en otra red si la identidad de los bandos persiste
mientras cambia la intensidad de la división.

**C1 y C2 · [Auditoría de persistencia](research/persistence.md).** En un panel
fijo de 131 países, los cinco temas restantes anticipan derechos humanos en
los cinco quinquenios de la ONU. La posición relativa de los actores es más
estable que su clasificación en dos bandos. Un cambio de etiquetas por sí solo
no establece una reorganización política. En la [Corte Suprema](research/margins.md)
la transferencia se replica en otra composición judicial.

**C1 · [Comparación entre política y cine](research/cross-domain.md).**
A tamaños de grupo fijos, el consenso de la red supera una regla basada en
frecuencias individuales en la Corte (+12,99 puntos de acierto balanceado)
y en la ONU (+1,14), pero queda por debajo en MovieLens (−0,84).
La alineación entre capas de entrada por sí sola no predice qué capa
reservada será fácil de recuperar.

**Próxima prueba.** En otra red con decisiones repetidas, estimar si los
grupos alternan entre apoyo y rechazo en entrenamiento. Medir en decisiones
nuevas si la estructura añade información sobre las frecuencias individuales.
Mantener como controles los casos sin mejora.

El [control de la supra-Laplaciana](research/supra-controls.md) muestra por qué
la alineación de los ejes ajustados no basta para validar la transferencia.

## Evidencia y límites de los métodos

**Primera línea de investigación.** [Dimensión temática y cambios de eje](research/dimensionality.md)
reúne la hipótesis, los controles y la cobertura disponible en Chile.
La [revisión dirigida](research/prior-art.md) sitúa la propuesta frente a los
métodos existentes.

[Primer piloto de dimensión y rotación](research/pilot.md). En simulaciones,
la dimensión distingue convergencia de rotación conjunta. En Chile, las cinco
ternas con cobertura suficiente para el piloto cambian de tendencia al
regularizar los grados. La [prueba de potencia en topologías chilenas](research/power.md)
favorece al estimador regularizado para un cambio de eje localizado en un tema.
El [contraste temporal](research/temporal-null.md) deja la caída media
dentro de la referencia de un eje persistente. La señal exploratoria de
pensiones, proceso constituyente y salud requiere una réplica independiente.

[Robustez del cambio al retirar una capa](research/robustness.md). Dos escenarios
con la misma dimensión inicial y final se distinguen al examinar la menor
ganancia de alineación tras retirar un tema. El siguiente paso es calibrar
esta prueba con los patrones de participación reales de cada fuente.

[Recuperación con igual presupuesto de observaciones](research/recovery.md).
Comparar la señal esperada con la recuperación espectral cerca del cruce
entre sumar temas y sumar períodos. Repetir con varios tamaños y grados
antes de proponer un umbral de detectabilidad.

## Qué observar

En cada periodo con antagonismo (Cl1), estimar los bandos dejando fuera un
tema completo. Medir si anticipan las relaciones positivas y negativas del
tema excluido (Cl2). Repetir con información disponible hasta el periodo
anterior (Cl3). Reservar las etiquetas externas para validar los bandos (Cl4).
Las definiciones y los nulos actuales están en [DF4](df4.md).

La primera figura será un mapa de temas por periodo. Cada celda mostrará
cuánto supera el acierto balanceado al de su modelo nulo, junto con la
cobertura de pares evaluables. Marcar las celdas sin soporte suficiente.
Comparar ese mapa con los cambios de bando entre actores comunes.

- **Eje compartido.** La predicción se transfiere a varios temas excluidos
  y al periodo siguiente.
- **Conflictos cruzados.** Hay antagonismo persistente dentro de los temas,
  pero cada tema se predice mejor desde su propia historia.
- **Reorganización.** La transferencia dentro del periodo se mantiene
  mientras cae la del pasado al presente. Comprobar si coincide con
  rotación de actores, cambios de cobertura o un cambio de bandos.

## Prototipos por fuente

### 1. Asamblea General de la ONU · países por asunto y quinquenio

La [versión pública de UN Votes](https://github.com/rfordatascience/tidytuesday/tree/main/data/2021/2021-03-23)
ofrece una réplica con votos observados y seis asuntos. De 6.202 votaciones
entre 1946 y 2019, 2.708 tienen una etiqueta temática y 1.391 tienen varias.

- [x] [Piloto de votos registrados](research/vote-replication.md) con dos décadas
  de la ONU y dos quinquenios de la Corte Suprema de EE. UU. Se detecta alineación
  entre temas. En la ONU la dirección del cambio depende de una capa.
- [x] Evaluar la transferencia de los otros cinco temas al conflicto palestino
  en 1995–1999. La ventaja sobre el nulo estratificado fue de dos puntos.
- [x] Contrastar E5 con márgenes fijos y una réplica judicial en 2012–2014.
- [ ] Unir `issues.csv`, `roll_calls.csv` y `unvotes.csv` por `rcid`.
  Empezar con los 1.897 identificadores de tema único de 1980 a 2019.
  Los seis asuntos tienen entre 13 y 84 votaciones por quinquenio en
  esas ocho ventanas. Si se incluyen varios temas por voto, excluir de
  entrenamiento todos los identificadores presentes en la prueba.
- [ ] Comparar votos sí/no entre países con suficientes votos comunes.
  Tratar abstenciones por separado y medir sensibilidad a su codificación.
  Contrastar el acuerdo observado con permutaciones que preserven los
  márgenes de voto por país y resolución dentro de cada tema y ventana.
  Esto permite distinguir un eje común de una mayoría casi unánime.
- [ ] Probar si el eje de desarme y armas nucleares anticipa el conflicto
  en derechos humanos, y si esa transferencia cambia entre quinquenios.

### 2. Chile · noticias por tema y semestre

- [x] [Descubrir temas abiertos con embeddings locales y BERTopic](research/edge-topics.md).
  La misma entrada admite textos de otros dominios.
- [x] [Comparar ocho configuraciones](research/topic-pilot.md) en los mismos
  5.000 fragmentos con nombres visibles y enmascarados.
- [x] Preparar formularios ciegos para 100 extractos del piloto abierto.
- [ ] Completar las dos lecturas y conciliar los asuntos propuestos.
- [x] [Auditar el corpus completo](research/corpus-audit.md).
- [ ] Revisar los grupos completos antes de fijar las capas.
- [x] [Comparar métodos temáticos y comunidades con neutrales en varios dominios](research/experiments/05/README.md).
- [x] [Simular pérdidas de vínculos, inversiones de signo y exclusión de etiquetas ambiguas en la tesis](research/experiments/04-noise.md).
- [x] [Fijar los actores elegibles por tema de origen](research/experiments/04.md).
- [x] [Medir transferencia y dimensión efectiva en 13 temas](research/experiments/03.md).
- [x] [Comparar los dos ejes históricos en las mismas parejas](research/c2-matched.md).
- [x] [Piloto temporal con la red pública de la tesis](research/c2-pilot.md).
- [ ] [Contrastar C2 en parejas nuevas y recurrentes](research/status.md)
  con los temas por titular y luego con las capas revisadas.

- [x] [Explorar temas desde la cita y su entorno](research/chile-topics.md).
  Medir cobertura y actores compartidos antes de estimar los bandos.
- [ ] Validar las etiquetas con dos lectores en 300 casos y comparar
  titular, cita y contexto antes de fijar las capas.

- [x] [Chile v5](research/chile-v5.md). Probar una partición por cuatrienio
  en previsión y seguridad pública, con controles de cobertura y selección.
- [ ] Auditar manualmente temas y signos, en especial las parejas nuevas
  de previsión en 2022–2025.

Usar [la tabla agregada de la tesis](https://github.com/bpalas/signed-cleavage-chile/tree/main/data/mart)
y conservar los conteos positivos y negativos por pareja, tema y semestre.
Al excluir `otro` y `no_politico` y exigir más del 60 % de interacciones
del mismo signo, quedan 56.566 filas en 372 de 375 combinaciones posibles
de 15 temas y 25 semestres. La mediana es de 84 pares por celda ocupada,
pero 58 celdas tienen menos de 30. Son cifras de cobertura del archivo
publicado, previas a cualquier filtro de actividad.

- [ ] Comparar semestres y años. Medir por celda cuántos actores y pares
  tienen historia suficiente y cuántos signos de cada clase se observan.
- [ ] Contrastar el periodo alrededor de 2019 con el resto de la serie.
  Estimar también los cambios sin fijar una fecha. Separar pares recurrentes
  de pares ausentes del entrenamiento para medir cuánto aporta la estructura.

### 3. DerStandard y Birdwatch · interacciones entre usuarios

Priorizar [el corpus de foros de Fraxanet et al.](https://doi.org/10.1038/s41597-026-07267-3)
por sus votos con signo y etiquetas temáticas. En la [visualización de
DerStandard](https://emmafrax.github.io/scatter.html) hay 79 puntos de nivel
tema y 121 de subtema. La correlación de Spearman entre SAIr y proporción
negativa es 0,239 y −0,004 respectivamente (trazas de puntos, sin ponderar,
[versión consultada](https://github.com/emmafrax/emmafrax.github.io/blob/3aa2669aa47c887477b03f7c1227f409d32ec1f4/scatter.html)).
Son resúmenes descriptivos. La diferencia entre niveles motiva comprobar
si la transferencia entre temas depende de la granularidad.

- [x] [Comparar los tres niveles de DerStandard y evaluar Birdwatch](research/fraxanet.md).
  Dos clases muestran transferencia entre motivos de verificación. La señal
  temporal es sensible a conservar una nota por tuit. El acceso a los
  datos originales de DerStandard y OSF devolvió HTTP 403.
- [x] [Probar cinco temas inferidos del texto en Birdwatch](research/fraxanet.md#transferencia-entre-temas-en-birdwatch).
  Elecciones, pandemia y policía muestran transferencia incluso en parejas
  sin notas comunes en entrenamiento. La persistencia queda abierta.
- [x] [Reservar dos capas a la vez](research/joint.md) en Birdwatch y en
  un panel distinto de MovieLens. Ningún par supera el criterio principal.
  Dos cambios de bando explican la sensibilidad en el panel común de
  pandemia y elecciones.
- [x] [Repetir la prueba conjunta en DerStandard](research/derstandard-pilot.md),
  enero–marzo de 2019, con el hilo como unidad. Una partición predice dos temas
  reservados: +25,7 y +15,3 puntos en política nacional e internacional.
- [x] Verificar los enlaces en los datos originales. Votante, autor, comentario
  y tema enlazan. Los votos no tienen fecha propia, solo la de su comentario.
- [x] [Replicar en abril–junio de 2019](research/derstandard-pilot.md#réplica-en-abriljunio-de-2019)
  sin cambios. Ventajas de 24,6 y 13,3 puntos en los mismos temas.
- [x] [Evaluar la partición congelada](research/derstandard-persistence.md) de
  enero–marzo de 2019 hasta 2022. Predice en 12 trimestres, salvo `sport` y `web` en uno.
- [x] [Separar desgaste gradual de quiebre](research/derstandard-persistence.md#ampliación-a-todos-los-trimestres-de-2020-y-2021)
  con todos los trimestres. Indicio de quiebre desde octubre de 2021. El desvío
  del invierno anterior se concentra en artículos sobre coronavirus.
- [ ] Comparar etiquetas amplias y finas con igual volumen de votos.
- [ ] Usar BW1, BW2 y DerStandard agregado para contrastar particiones con
  [Fraxanet et al. (2024)](https://osf.io/ey5ct/). Reutilizar el
  [lector de spectral-cleavage](https://github.com/bpalas/spectral-cleavage/blob/main/src/scleavage/datasets/fraxanet.py).
  Sus etiquetas provienen de optimizar la frustración sobre el grafo y
  sirven como referencia algorítmica. Para Cl4 hacen falta grupos externos.

### 4. Qué ampliar en las otras redes

| Red | Prototipo | Límite que hay que controlar |
|---|---|---|
| [Senado de EE. UU.](https://github.com/unitedstates/congress) | Los votos de 1945 a 2022 ya tienen [proyecto y tema](research/senate-topics.md). Falta compararlos con el [análisis temporal](supra.md) en los mismos años. | El grafo agregado pierde el tema. Reservar el partido para Cl4. Los años 1989–2016 esperan un protocolo. |
| [Travian](df4.md) | Usar las cuatro semanas disponibles para probar si comercio y mensajes anticipan entre qué jugadores habrá ataques. | La acción determina el signo. Permutar destinos preservando actividad por tipo y semana. Cuatro ventanas limitan las inferencias sobre regímenes largos. |
| [Reddit Hyperlinks](https://snap.stanford.edu/data/soc-RedditHyperlinks.html) | Recuperar fechas y enlaces en títulos y cuerpos desde la fuente original. Comparar comunidades por trimestre como prueba fuera de la política institucional. | Son canales de enlace. Auditar duplicados, dirección y la distinción entre sentimiento negativo y ausencia de negatividad antes de interpretar los signos. |

## Cerebro · ¿puede replicarse un eje inducido por el procesamiento?

En [BrainSpace](brain-replication.md) la partición de un grupo predice
los signos residuales de otro con 92,1 % de acierto balanceado. Un modelo
con cargas no negativas alcanza 90,8 % (densidad del 10 %). Usar esta
comparación como control para el modo de mercado en FF49. La transferencia
entre grupos mide reproducibilidad. La persistencia requiere datos temporales.

## Primer control reproducible

Ejecutar `.venv/bin/python scripts/simulate_multiplex.py` desde la raíz.
En `data/processed/synthetic/` quedan los grafos Arrow, los temas y los
bandos plantados de la semilla 0 y `multiplex-scores.csv` con las diez
semillas. Cada escenario usa 400 actores, ocho periodos y tres temas de
3.000 pares disjuntos por periodo y tema. Entre escenarios se conservan
los pares y los sorteos del ruido. Se invierte el 15 % de los signos en
esperanza (50 % en el control sin señal).

El eje de referencia usa el vector propio de mayor valor algebraico de la
adyacencia con signo. Se predice el signo de cada par en C multiplicando
los lados estimados de sus extremos. En t=4, la mitad de los actores cambia
de lado en todos los temas o solo en C. Acierto balanceado medio en porcentaje:

| Escenario | A+B actuales → C en t=4 | A+B anteriores → C en t=4 | A+B actuales → C en t=5 | C anterior → C en t=5 |
|---|---:|---:|---:|---:|
| Estable | 85,1 | 85,1 | 85,0 | 84,7 |
| Cambian todos los temas | 85,1 | 49,8 | 85,0 | 84,7 |
| Cambia solo C | 49,8 | 49,8 | 50,0 | 84,7 |
| Ruido | 50,3 | 50,1 | 50,3 | 50,3 |

Cuando solo C se reorganiza, recupera predictibilidad desde su propia
historia al periodo siguiente. Ese contraste permite distinguir un eje
propio del ruido en este control idealizado. Falta medir la sensibilidad a
cambios parciales, escasez de observaciones y acoplamiento espectral.

## Cómo validar la extensión espectral

El [prototipo temporal](supra.md) acopla copias activas de un actor en
periodos consecutivos. La [extensión en Julia](research/supra-controls.md) usa una Laplaciana con signo
por tema y periodo, con dos pesos independientes.

$$
\mathcal L = \bigoplus_{t,\ell} L^\pm_{\ell,t}
+ \omega_T L_{\mathrm{tiempo}} + \omega_L L_{\mathrm{temas}}.
$$

- [x] Contrastar acoplamientos fijos en paneles completos con bandos estables,
  temas cruzados, quiebre conjunto y signos al azar (M2).
- [ ] Simular capas alineadas y cruzadas con bandos estables, cambios
  graduales y quiebres abruptos. Variar también la rotación de actores y
  la densidad manteniendo los bandos fijos. Medir recuperación de bandos,
  error de fecha del quiebre y falsas alarmas.
- [ ] Comparar el eje por periodo, PCD, acoplamiento solo temporal,
  solo temático y conjunto. Elegir los pesos en datos de entrenamiento.
  Evaluar sobre los mismos pares y publicar cobertura, acierto por signo
  e incertidumbre por periodo. Registrar también los casos sin mejora.
- [ ] Repetir el ajuste bajo permutaciones de identidades entre capas
  dentro de estratos de actividad, conservando la estructura de cada grafo.
  Romper por separado la correspondencia temática y la temporal. Exigir
  evidencia fuera de muestra antes de interpretar un modo localizado
  como régimen o un consenso inducido por el acoplamiento como clivaje.

Puntos de partida para la revisión metodológica
[de la supra-Laplaciana temporal](https://arxiv.org/abs/2409.11984)
y [del seguimiento de subespacios espectrales](https://arxiv.org/abs/2412.07378).

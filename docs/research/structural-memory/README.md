# ¿Cuánto dura la memoria de una división política?

**Decisión de investigación · 27 de diciembre de 2026 · COMPLEX NETWORKS 2026 / PLOS Complex Systems**

**Pregunta para el artículo.** Si la intensidad del conflicto vuelve a un nivel conocido, ¿vuelven a enfrentarse los mismos actores por los mismos asuntos?

**Título de trabajo**

*When Polarization Returns, Does the Same Divide Return? Structural Memory in Temporal Signed Networks*

Priorizaría el experimento 10 con un cambio de objeto. Lo que podemos medir ahora es la **semejanza de la estructura de acuerdos** entre dos fechas. El desafío científico es determinar cuándo su pérdida revela un realineamiento y cuándo se explica por cambios en el peso de divisiones preexistentes. El experimento 08 ofrece una alternativa con evaluación reservada ya realizada. Mantendría ambos como trabajos distintos.

Es una propuesta de investigación tras explorar los datos. Conserva la pregunta de la [PR 54](https://github.com/bpalas/signed-networks-cleavages/pull/54), evita interpretar una correlación como el porcentaje de personas estables y especifica un contraste que puede fallar. Este informe no cambia la especificación ni el protocolo de confirmación. No se usó ninguna reserva nueva.

## 1. Una pista que ya se puede medir

El [experimento 10](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides) estudia a las mismas personas a varias distancias. Para el Senado, su comparación exploratoria con intensidad parecida promedia 32 orígenes a dos años y 33 a ocho. Esas listas difieren. En el foro, los horizontes también admiten números de años iniciales diferentes.

**Nuevo contraste.** Fijamos el origen, la población y, en el foro, la sección. Para cada origen con dos horizontes estimamos la caída emparejada de semejanza, en puntos de la escala de 0 a 100. Cada origen o combinación origen–sección pesa una vez. Se conservaron los valores estimados sin recortar. Las dos comparaciones usan un horizonte largo cuatro veces mayor que el corto. La elección es exploratoria.

| Sistema y horizontes | Regla | Pares | Semejanza corta → larga | Caída media | Pares con caída |
|---|---|---:|---:|---:|---:|
| Senado de EE. UU., 2 → 8 años | Todos | 56 | 92,63 → 81,69 | 10,93 | 43 |
| | Ambas intensidades entre 0,80 y 1,25 veces la inicial | 21 | 94,62 → 85,91 | **8,72** | 16 |
| | La intensidad lejana es más próxima a la inicial | 22 | 91,89 → 81,66 | 10,23 | 15 |
| DerStandard, 1 → 4 años | Todos | 25 | 88,79 → 62,61 | 26,18 | 25 |
| | Ambas intensidades entre 0,80 y 1,25 veces la inicial | 11 | 89,47 → 62,30 | **27,18** | 11 |
| | La intensidad lejana es más próxima a la inicial | 10 | 83,32 → 57,82 | 25,50 | 10 |

![Semejanza emparejada con un origen común en las dos redes](paired.svg)

Las caídas usan las medias antes de redondear. La última regla de cada sistema compara distancias absolutas logarítmicas al origen, sin exigir la banda. Que la intensidad lejana esté más cerca no implica que haya vuelto estadísticamente al valor inicial. Las reglas se solapan.

- **Sensibilidad.** Si las tres intensidades deben ser mutuamente comparables (máxima / mínima ≤ 1,25), la caída es 9,25 puntos en 16 orígenes del Senado y 26,27 en 10 del foro. Con la banda inicial, al excluir cada década inicial por turno en el Senado, la caída varía entre 7,19 y 9,71 puntos. Al excluir cada año inicial del foro, varía entre 23,93 y 31,23. Son sensibilidades, sin interpretación de intervalo de confianza.
- **La objeción principal.** Si exigimos que ambos intervalos marginales del 90 % de los factores queden enteros dentro de la banda, sobreviven **0 de 56** en el Senado y **1 de 25** en el foro. Es una comprobación conservadora sobre los intervalos publicados, sin recalibrar su dependencia. Una estimación puntual próxima no acredita equivalencia. Los datos permiten hablar de intensidades estimadas parecidas. La igualdad de intensidades sigue abierta.
- **Cobertura.** Los 11 pares del foro cubren cinco orígenes, cuatro de internacional, dos de economía, cuatro de deporte y uno de tecnología. Ninguno es de política interna. Los diez casos de mayor proximidad abarcan cinco secciones y solo tres orígenes. Los mil usuarios se eligieron por alta actividad sostenida durante todo el período. En el Senado el panel es común a los horizontes de cada origen, pero varía de uno a otro.
- **Dependencia.** Un mismo año interviene en muchos pares. Las caídas no son ensayos independientes. No asignamos un valor p binomial, ni el intervalo del contraste sin emparejar. Comparar el tamaño de los descensos entre instituciones exigiría igualar tiempos, exposición y selección. Los resultados completos incluyen 2 → 4 años en ambos sistemas.

La comparación de largo plazo complementa el hallazgo inmediato de la rama. De 99 transiciones consecutivas del Senado, 25 muestran un cambio de intensidad según su regla y conservan 90,08 % de semejanza media. Diecisiete de las 25 se concentran entre 1867 y 1931. En el foro hay 8 de 40 con 84,32 % de semejanza media. Son pocos y su límite inferior es 79,96 %. Clasificar simultáneamente ambos cambios deja sin cuadrante 95 de 99 pasos y 35 de 40. Por eso conviene estudiar una curva de semejanza por horizonte y publicar cuántos casos quedan fuera.

## 2. Qué miden los triángulos y qué no identifican

El [estimador](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/scripts/divides.py) compara productos de tres relaciones obtenidas en bloques distintos de noticias o votaciones. Ajusta tendencias individuales y cuenta los triángulos observados. Para entender su límite ideal, consideremos afinidades residuales simétricas de población A y B, cobertura uniforme y momentos poblacionales. En esta simplificación densa

$$
b_A=\operatorname{tr}(A^3)^{1/3}, \qquad
K(A,B)=\tfrac{1}{2}\left[
\frac{\operatorname{tr}(A^2 B)}{b_A^2 b_B}+
\frac{\operatorname{tr}(B^2 A)}{b_B^2 b_A}
\right].
$$

Para un solo eje por fecha, con $A=b_A uu^\top$, $B=b_B vv^\top$ y vectores unitarios, $K=(u^\top v)^2$. Solo con membresías binarias de igual magnitud, orientación alineada y ponderación uniforme se obtiene $K=(1-2p)^2$, donde $p$ es la proporción que cambió de lado. La concentración de votos y la mezcla de ejes debilitan esa traducción. La muestra finita incluso puede producir estimaciones superiores a uno.

### Dos mecanismos que los triángulos confunden

Sean $P,Q$ dos proyectores ortogonales entre sí de rango uno. Para $A=P+Q/2$ y $B=P/2+Q$ los actores conservan su posición sobre ambos ejes. Solo cambia su importancia. Los momentos puros son $9/8$, los dos mixtos $3/4$, el factor de intensidad es 1 y $K=2/3$.

Ahora tomemos dos proyectores de rango uno sobre direcciones con coseno al cuadrado $2/3$, y multipliquemos cada proyector por $(9/8)^{1/3}$. Reproducen **los cuatro momentos anteriores** con una dirección que cambia. El ejemplo es poblacional. La estimación en una red finita con diagonal excluida, pesos irregulares o datos faltantes exige calibración propia. La semejanza del 67 % de internacional en 2014–15 frente a 2016–17 es compatible numéricamente con los dos mecanismos. No diagnostica cuál ocurrió.

### Una prueba que añade información de red

Para matrices simétricas, por expansión de la norma y ciclicidad de la traza,

$$
D(A,B)=\operatorname{tr}(A^2B^2)-\operatorname{tr}(ABAB)
=\tfrac12\|AB-BA\|_F^2.
$$

Los productos corresponden a dos ordenaciones temporales de recorridos cerrados de cuatro pasos. Normalizando por $b_A^2 b_B^2$, la diferencia vale 0 en la mezcla de los ejes ortogonales fijos y $2/9$ en el giro de rango uno. Esto da una prueba de que información de orden cuatro separa **estos** ejemplos con idénticos triángulos. La identidad algebraica es estándar. La contribución a investigar es su utilidad con observación incompleta de redes firmadas.

**Límites exactos.** Un reemplazo por un eje ortogonal también da cero. Ejes fijos no ortogonales que cambian de peso pueden dar un valor positivo. La traza incluye recorridos con vértices repetidos. Excluirlos, o promediar sobre soportes distintos, cambia la cantidad estimada. Los votos del mismo artículo tampoco son independientes. No hay identificación universal de personas a partir de estos momentos.

**Control complementario.** Aprender antes del período de evaluación un espacio de baja dimensión de ejes temáticos estables. Fijar su dimensión usando solo datos históricos separados. Medir qué parte de la estructura posterior queda fuera de ese espacio, frente a una mezcla que solo varía los pesos y frente a un espacio reestimado. Usar votos independientes para estimar y evaluar. Si los ejes históricos explican lo observado, la lectura de realineamiento pierde apoyo. Sin un anclaje externo, incluso una salida del espacio se describe como cambio relacional.

## 3. Decisión entre líneas

Usé cuatro criterios. El efecto debe ser medible, sobrevivir a un rival sencillo, contestar una pregunta de redes y admitir una prueba independiente que pueda contradecir la conclusión. La clasificación científica es un juicio de trabajo. La [tabla de experimentos](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments) y el [inventario de ramas](branches.md) permiten reconstruir la evidencia sin contar dos veces commits compartidos.

| Frente | Qué sobrevive a los controles | Papel en la decisión |
|---|---|---|
| 01, 01b, 01c y 02 | 01 mejora la referencia en cinco de seis escenarios, pero la precisión de acuerdos sigue bajo 50 %. En Birdwatch la alta precisión por signo de 01b cubre 3,6 %. El 01c inicial queda en torno a 57 % para conflicto. En 02 el eje reciente gana cobertura sin una ventaja clara en las mismas parejas. | Mantener denominadores, precisión por signo y abstención. Evitar una contribución centrada en pronóstico general. |
| 03, 04 y 05 | Hay transferencia entre temas. Fijar actores deja cuatro cruces comparables. El eje agregado supera en promedio a la variante temática elegida en las dos pruebas de 05. | El modelo de un solo eje es un rival obligatorio. |
| [06](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/06-layers) y [07](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/07-chile-validation) | Cambia la alineación entre temas según el sistema. Chile tiene alrededor de 62 % de acierto temático según lectores modelo. La revisión humana sigue pendiente. | Separar actividad, error de etiquetas y cambio de agenda antes de hablar de transversalidad. |
| [08](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/08-early-votes) | Diez votos al azar en 212 votaciones nuevas del Parlamento Europeo detectan baja alineación de otras personas con el eje histórico. AUC 0,9008 [0,8667, 0,9320]. En 106 votaciones divididas, 0,9291. El comparador por grupos logra 0,8913 en el total. La diferencia de AUC es 0,0096 [−0,0072, 0,0261]. | **Mejor evidencia confirmatoria existente.** Problema propio de muestreo de redes bipartitas. No es un pronóstico anterior a observar votos ni una prueba de superioridad frente a grupos. |
| [09](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/09-reach), [B10](https://github.com/bpalas/signed-networks-cleavages/pull/53) y [alcance estricto](../predictive-memory.md) | El cruce esperado local/global no se sostiene. En Chile, los diez intervalos frente a coalición incluyen cero. La prueba pública más estricta, con afiliaciones fechadas, carece de pares elegibles. | Preservar los resultados negativos y separar falta de soporte de evidencia adversa. |
| [10](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides) y [calibración B3](https://github.com/bpalas/signed-networks-cleavages/pull/43) | Hay estructura transferible. La deriva aparente depende de la calidad de la medición. Los cambios observados también admiten una mezcla variable de divisiones fijas. | **Primera elección para investigar.** Medir qué se conserva y probar cuándo podemos identificar el mecanismo. |
| [Extensión 2022](https://github.com/bpalas/signed-networks-cleavages/pull/52) | El eje de 2019 sigue superando el nulo en ambas secciones políticas, entre 10,4 y 16,5 puntos en 2022 T2–T4. La señal de octubre de 2021 queda en 1,5 puntos, debajo de los 2 exigidos. Hay divisiones propias fuertes en 82 de 243 celdas asunto–semestre. | Prueba de heterogeneidad para el modelo de mezcla. La reserva ya se usó. |
| [Márgenes fijos](https://github.com/bpalas/signed-networks-cleavages/pull/14), [transferencia direccional](https://github.com/bpalas/signed-networks-cleavages/pull/15) y [Rust](https://github.com/bpalas/signed-networks-cleavages/pull/11) | En el Senado el exceso mediano de alineación pasa de 42,20 a 13,51 puntos al cambiar el nulo. En la ONU pasa de 2,61 a −0,01. La transferencia entre temas no sustituye de forma robusta el historial propio. | Incluir un nulo sobre datos bipartitos y otro sobre la proyección. El motor acelera el cálculo, pero el rendimiento computacional responde a otra pregunta. |

El [resumen del 10](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides/summary.csv) deja cinco cambios medibles en la ONU, ninguno con intensidad claramente distinta. Retiro la interpretación anterior de 1990 como realineamiento demostrado. En el foro, el estimador de triángulos da para política interna 0,24 → 0,37 → 0,19 en 2014–15, 2015–16 y 2021–22. Las brechas crudas entre bandos de otra sesión estiman otra cantidad. Mezclarlas en una serie sería incorrecto.

## 4. Plan de investigación que puede fallar

1. **Definir el objeto.** La red primaria es bipartita y temporal, con votos firmados de personas sobre objetos. El análisis proyectado usa las mismas personas, bloques y oportunidades en cada comparación. Informar la cobertura de los que salen, el peso de cada tema y el efecto de igualar el número de votos por persona y por artículo. Reservar *clivaje* para una división antagónica, transversal y persistente. El anclaje social requiere evidencia externa.
2. **Validar la medición antes del relato.** Simular con los patrones observados de actividad y ausencia. Incluir un eje fijo con intensidad variable, giro de un eje, dos ejes fijos con pesos cambiantes, ejes oblicuos y reemplazo ortogonal. Repetir con ruido individual, recambio de actores y cambio de volumen. Comparar triángulos, recorridos de cuatro pasos en bloques separados y error de proyección sobre el espacio histórico. Contrastar con alineación matricial centrada, subespacios por tema y bloques dinámicos. No reutilizar el mismo artículo para estimar y evaluar una relación.
3. **Criterio de avance propuesto.** Antes de abrir otra muestra, en simulaciones con coberturas realistas exigir a la regla que declara un giro una tasa de falsos positivos de como máximo 10 % frente a mezclas fijas y potencia de al menos 80 % para giros de referencia con $K=2/3$. Publicar la incertidumbre Monte Carlo y los casos no identificables. Estos márgenes son propuestas, no reglas ya acordadas. Si falla, limitar el resultado a memoria relacional o priorizar 08.
4. **Prueba empírica.** Conservar como contraste principal la caída media emparejada en el panel completo. Usar el margen de intensidad como sensibilidad y modelar continuamente la distancia logarítmica de intensidades con incertidumbre de medición. Repetir dentro de asuntos con soporte, reponderando a agenda constante. Estimar los ejes con datos independientes de los usados para elegir períodos. Remuestrear tramos temporales que cubran el horizonte largo y bloques de actores, reestimando todas las etapas. Hacer placebos dentro de períodos y permutar votos compatibles con márgenes de ambos lados. Si la pérdida la reproduce el control de agenda y ruido, retirar la interpretación de realineamiento.
5. **Confirmación independiente.** El [protocolo de la Cámara](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides/protocol.md) propone otro contraste primario, aún sin sellar. Mantenerlo distinguible. Toda enmienda debe fecharse y fijarse antes de usar la Cámara. Una redistribución de temas en el Senado y la Cámara puede responder a los mismos hechos históricos. Para generalización social hará falta otra comunidad. Aquí se mantuvieron fuera la Cámara, los congresos 101–114 del Senado y la ONU anterior a 1980.
6. **Si la medición no distingue mecanismos.** El artículo alternativo sería *How Many Votes Reveal a Cross-Cutting Issue?* Reproducir el [protocolo del 08](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/08-early-votes/protocol.md) y contrastar los seis ejes con una estimación directa de la correlación con el primero a partir de los diez votos. Comparar con el modelo por grupos sobre las mismas personas y la misma definición de cruce. Los resultados de selección activa son secundarios. Requieren replicación en otra institución.

**Figuras decisivas.** Dos mecanismos conocidos con idénticos triángulos y distinto contraste de orden cuatro. Después, las trayectorias emparejadas y su cobertura, incluidas las indeterminadas. Finalmente, la comparación entre mezcla estable y cambio de estructura fuera de muestra. El artículo debe poder sobrevivir si la última figura favorece la mezcla.

## 5. Posicionamiento editorial y antecedentes

El interés para ciencia de redes está en la identificación de una estructura en redes firmadas que evolucionan. El Senado ofrece una prueba histórica con afiliaciones, y el foro permite evaluar el problema bajo actividad desigual. Evitaría presentar como novedad el aumento del conflicto en 2015, el seguimiento temporal de comunidades o la distinción conceptual entre intensidad y composición.

| Antecedente prioritario | Qué exige comparar |
|---|---|
| [Fraxanet et al., PNAS Nexus, 2024](https://doi.org/10.1093/pnasnexus/pgae276) | Antagonismo y alineación en el mismo foro. Medir cuánto depende la conclusión de fijar una división durante todo el período. |
| [Mucha et al., Science, 2010](https://doi.org/10.1126/science.1184819) | Comunidades temporales y multicapa. Contrastar con una partición acoplada, evitando imponer la persistencia que queremos medir. |
| [Matias y Miele, 2017](https://arxiv.org/abs/1506.07464) | Identificabilidad de pertenencias y conexiones en bloques dinámicos. Delimitar qué supuestos recuperan un giro. |
| [Baldassarri y Gelman, 2008](https://doi.org/10.1086/590649) y [Dong et al., 2014](https://doi.org/10.1109/TSP.2013.2296016) | Distinguir alineación de asuntos y afiliación. Comparar con distancias entre subespacios y no atribuir novedad a los proyectores. |
| [Poole y Rosenthal](https://www.taylorfrancis.com/chapters/mono/10.4324/9780203789223-5/party-realignment-congress-keith-poole-howard-rosenthal) | Usar el Congreso como contraste conocido. La historia del realineamiento legislativo tiene antecedentes directos. |

Esta selección surge de la [revisión del proyecto](../prior-art.md) y de las ramas 51 y 54. Falta una búsqueda bibliográfica independiente sobre conmutación de matrices de redes temporales, diagonalización conjunta y estimación de momentos de redes parcialmente observadas. La prioridad de la idea queda abierta.

La [especificación del equipo](https://github.com/bpalas/signed-networks-cleavages/blob/02d133ca100a0c08c244e5532fd911049aab68b2/docs/spec.md) usa el **19 de marzo de 2027** como objetivo. No se pudo verificar aquí la convocatoria oficial de [PLOS Complex Systems](https://journals.plos.org/complexsystems/) ni el requisito de participación o invitación de [COMPLEX NETWORKS](https://complexnetworks.org/). No presentar esa fecha como plazo confirmado. Verificar elegibilidad, relación con actas previas, calendario y datos publicables antes del envío. Preparar desde ahora un paquete reproducible de datos agregados, generador sintético y condiciones de acceso a las fuentes restringidas.

## Reproducción

[Resultados completos](paired.csv) · [Programa](audit.mjs) · [Ramas y revisiones](branches.md)

Se recalcularon los contrastes a partir de las tablas agregadas de la PR 51, sin repetir la extracción de votos individuales. El programa también verifica los cuatro momentos cúbicos, los dos contrastes de cuarto orden y la excepción ortogonal. Desde la raíz de un clon con Node.js 18 o posterior y Git, se puede recuperar el commit de datos sin cambiar la rama de trabajo.

```bash
git fetch origin refs/pull/51/head
node docs/research/structural-memory/audit.mjs > resultado.csv
diff -u docs/research/structural-memory/paired.csv resultado.csv
```

También se puede pasar como argumento al programa una carpeta con los dos archivos de origen, [Senado](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides/distances-senate.csv) y [foro](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides/map-derstandard.csv), en la revisión indicada. Las reglas numéricas usan la banda de factores entre el número y su recíproco. `mutual` exige que la razón máxima/mínima de los tres niveles sea como máximo 1,25. `ci90` exige dos intervalos marginales completos en la banda. `closer` usa distancia logarítmica al origen. `min_leave_pp` y `max_leave_pp` omiten por turno un bloque de origen. Los campos vacíos indican falta de soporte.

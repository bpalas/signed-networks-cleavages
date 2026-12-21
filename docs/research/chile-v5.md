# Chile v5 · ¿Una división anticipa dos debates distintos?

## Lectura para el equipo

Ghasemian, Zhang, Clauset, Moore y Peel (2016).
[Detectability Thresholds and Optimal Algorithms for Community Structure in Dynamic Networks](https://doi.org/10.1103/PhysRevX.6.031005),
*Physical Review X* 6, 031005. [Acceso abierto](https://arxiv.org/abs/1506.06179).

La pregunta para la reunión es qué cambia en su umbral cuando la información
de grupo está en el signo de un vínculo observado y la prensa selecciona qué
parejas observamos. Revisar el modelo dinámico, la condición de detectabilidad
y el contraste entre propagación de creencias y estimación espectral. En
nuestro [modelo](emergence.md) el 55 % es un criterio operativo. El artículo
estudia límites de recuperación en un modelo de bloques dinámico específico.

## Diseño exploratorio fijado antes de estimar los bandos

Hugging Face, bpalacios/red-v5-chile, revisión
`61fd0cafc85a4fad812233a96da290761bdf7313`. Mantener archivos privados.
Usar 2014–2017, 2018–2021 y 2022–2025. Excluir el año parcial 2026.
Conservar relaciones positivas y negativas entre actores del padrón. Agrupar
cada pareja sin dirección por artículo y luego por bloque, tomando la mayoría
en cada paso y descartando empates. Cada pareja aporta un voto por capa.

Reservar dos conjuntos de artículos por palabras en los titulares, previsión
(pensiones, AFP, jubilación y términos previsionales) y seguridad pública
(delincuencia, seguridad pública, crimen, narcotráfico y Carabineros).
Descartar titulares vacíos o que coincidan con ambas listas. Aprender un eje
regularizado de las relaciones del resto de los artículos. Exigir al menos
cinco vecinos en entrenamiento. Las etiquetas son aproximadas y el resto
puede incluir discusiones sobre los temas reservados.

**C1.** En cada bloque congelar una sola partición y predecir signo positivo
dentro de cada bando y negativo entre ellos. Usar acierto balanceado entre
signos. Comparar con 1.999 permutaciones de bandos dentro de estratos de
grado y proporción positiva en entrenamiento. Para cada bloque tomar el mayor
p unilateral entre ambos temas y aplicar Holm a los tres bloques.
Repetir sin parejas del entrenamiento y por separado con relaciones marcadas
quote_verbatim. Tratar ambos ejercicios como sensibilidad.

**C2.** En los dos bloques posteriores comparar predicciones del bloque
previo y del actual en idénticas parejas con pronóstico en ambos períodos.
Informar concordancia de etiquetas tras permitir una inversión global.
La selección de actores y la extracción automática pueden variar en el tiempo.

## Resultados de la prueba conjunta

Los dos archivos contienen 387.946 artículos y 1.336.017 registros de
relaciones. Se verificó la correspondencia por identificador y semestre.
Hay 441.023 registros de signo no neutro entre integrantes del padrón antes
de excluir 2026 y titulares vacíos o ambiguos. El entrenamiento usa 41.394,
66.952 y 74.569 artículos en los tres bloques. Las pruebas de previsión
usan 751, 2.588 y 2.202 artículos, las de seguridad 233, 1.006 y 1.488.

| Bloque | Actores con pronóstico | Previsión (pares) | Control | Seguridad (pares) | Control | p conjunta ajustada |
|---|---:|---:|---:|---:|---:|---:|
| 2014–2017 | 352 | 73,37 % (549) | 51,26 % | 72,86 % (266) | 51,70 % | 0,0015 |
| 2018–2021 | 430 | 74,97 % (1.709) | 50,01 % | 82,12 % (805) | 49,99 % | 0,0015 |
| 2022–2025 | 466 | 71,76 % (1.336) | 49,77 % | 84,20 % (1.051) | 49,80 % | 0,0015 |

Los estratos combinan grados de 5–9, 10–19, 20–39 o 40 y más con intervalos
de 20 puntos porcentuales de vínculos positivos. Las permutaciones conservan
los vínculos de prueba y el número de actores de cada bando por estrato.
El menor p individual posible es 0,0005. La corrección de Holm se realiza
por análisis. Este control difiere del de márgenes fijos para votos. Permite
evaluar una asociación condicional a la red extraída. No controla errores
sistemáticos de extracción, sesgo editorial ni afinidad partidaria conocida.

### Cuánto depende de la selección de noticias y parejas

- Al excluir toda pareja con registro firmado de entrenamiento del bloque,
  incluidos empates, ambos temas superan el control en los tres bloques.
  En 2022–2025 previsión cae a 58,84 % en 160 pares y seguridad alcanza
  85,90 % en 114 pares (p conjunta ajustada de 0,013). Una pareja nueva
  en el bloque pudo aparecer en años anteriores.
- Con registros marcados como cita literal los aciertos van de 72,21 % a
  83,52 %. La marca solo informa sobre el texto de respaldo.
- Como diagnóstico adicional se retiraron del entrenamiento artículos sin
  cuerpo o con raíces de los dos vocabularios en el cuerpo. Quedaron 35.838,
  50.859 y 54.977 artículos. El máximo cambio absoluto de acierto fue inferior
  a un punto porcentual. Los sinónimos siguen siendo una fuente de solapamiento.

### Continuidad temporal

Al alinear etiquetas, 83,49 % de 315 actores comunes conservan su bando entre
los dos primeros bloques y 82,97 % de 370 entre los dos últimos. Comparando
solo las parejas evaluables por los dos modelos obtenemos lo siguiente.

| Evaluación | Previsión, eje anterior → actual | Seguridad, eje anterior → actual |
|---|---:|---:|
| 2018–2021 | 69,00 % → 75,69 % | 74,25 % → 81,17 % |
| 2022–2025 | 67,93 % → 73,96 % | 76,43 % → 83,48 % |

El eje anterior retiene parte de la capacidad predictiva en el panel común.
El cambio es descriptivo. No se hizo una prueba temporal contra persistencia
de las mismas parejas. La proyección simétrica pierde dirección y las etiquetas
temáticas por titular requieren validación. Priorizar una auditoría manual
estratificada de temas, actores y signos, con dos lectores independientes,
antes de interpretar el contraste de previsión y seguridad.

## Reproducción

Con permiso de lectura y HF_TOKEN en el entorno, desde la raíz del proyecto

```bash
python -m scripts.fetch_chile_v5
OPENBLAS_NUM_THREADS=1 python -m scripts.chile_v5 > docs/research/chile-v5.csv
```

El lector comprueba los hashes SHA-256. El [CSV](chile-v5.csv) solo incluye
resultados agregados. No distribuir los textos ni las tablas privadas.

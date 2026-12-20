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

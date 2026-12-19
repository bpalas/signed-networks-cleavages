# ¿Una sola partición predice dos capas reservadas?

## Protocolo fijado antes de calcular los aciertos conjuntos

Para C1, estimar una vez la bipartición por consenso de proyectores
en las capas de entrenamiento. Congelarla y evaluar por separado en
dos capas excluidas, sin ajustar orientación, pesos ni umbrales. Restringir
la evaluación principal a personas con pronóstico y participación binaria
en ambas capas. Esta restricción usa cobertura, sin consultar el sentido
del voto. Reportar también cuántas contribuyen a objetos puntuados en ambas.
Exigir por objeto al menos tres respuestas binarias y ambos signos.

Usar acierto balanceado de pares con igual peso por objeto y la
[prueba condicional de márgenes fijos](margins.md) con 4.000 posiciones.
La hipótesis nula conjunta sostiene que al menos una capa carece de señal
frente a su control. Tomar el mayor de los dos valores p unilaterales
(prueba de intersección y unión). Conservar p = 1 si falta cobertura o el
control es constante. Reportar la menor ventaja de las dos en puntos.
Exigir ventaja positiva en ambas y p ajustado ≤ 0,05.

* **Birdwatch.** Reutilizar el [semestre y las cinco etiquetas](fraxanet.md).
  Recorrer los diez pares posibles. Holm sobre diez valores p conjuntos,
  incluso si algún contraste es indeterminado. El panel de entrenamiento
  requiere cinco votos en al menos dos de los tres temas restantes.
  Como sensibilidad repetir con la nota de menor identificador por tuit,
  ajustando los diez pares por separado. El semestre ya se exploró.
* **MovieLens 1M.** Usar los seis [géneros anteriores](cross-domain.md) y
  los 602 usuarios cuya cantidad mínima de calificaciones por género está
  entre cinco y nueve inclusive, contando neutros. Estos usuarios quedaron
  fuera del panel anterior. Algunas películas son compartidas. Reservar los
  dos primeros géneros en orden alfabético inglés, acción y aventura.
  Exigir 30 respuestas binarias por película en el panel antes de restringir
  a personas con pronóstico y cobertura común. Un solo contraste conjunto
  en esta fuente. La preferencia compartida no implica antagonismo social.

El éxito de un par implica transferencia simultánea para esa partición.
Distintos pares permiten distintas particiones. Ningún resultado demuestra
por sí solo persistencia temporal ni un eje único en toda la red.

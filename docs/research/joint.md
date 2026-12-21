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

## Resultado principal

En [Birdwatch](joint-birdwatch.csv) **ninguno de los diez pares** supera el
criterio conjunto corregido. Cuatro pares incluyen migración, donde el control
no varía. Los tres pares con menor p ajustado muestran ventajas positivas en
ambos temas. Cada fila usa una sola partición, aprendida de los otros tres
temas. Las ventajas se expresan en puntos porcentuales frente al control.

| Temas reservados A y B | Personas con cobertura común | Con notas puntuadas en ambos | Ventaja A | Ventaja B | p conjunto | p Holm |
|---|---:|---:|---:|---:|---:|---:|
| Pandemia y policía | 60 | 38 | 11,89 | 5,15 | 0,01025 | 0,1025 |
| Pandemia y elecciones | 42 | 35 | 5,65 | 10,72 | 0,01300 | 0,1170 |
| Elecciones y policía | 73 | 46 | 17,51 | 5,54 | 0,01425 | 0,1170 |

En [MovieLens](joint-movies.csv) 601 de 602 usuarios contribuyen en ambos
géneros. La división entrenada en comedia, crimen, drama y terror logra
55,17 % frente a 55,14 % en acción (293 películas), y 54,80 % frente a
54,78 % en aventura (59 películas). La ventaja es inferior a 0,04 puntos
en cada caso (p conjunto = 0,45775). Esta comparación no identifica qué
propiedad del dominio o del muestreo explica la diferencia con Birdwatch.

## Sensibilidad y diagnóstico posterior

Al [retener una nota por tuit](joint-one_note.csv), solo pandemia y elecciones
superan Holm (p ajustado = 0,0075). La partición aprendida en policía,
migración y armas alcanza 77,99 % frente a 66,52 % en pandemia y 90,54 %
frente a 66,00 % en elecciones. Son 35 y 25 notas, respectivamente, con 33
personas que aportan votos puntuados en ambos temas. Este resultado depende
de la preparación de los datos. Conservamos la conclusión principal.

Después de ver esta diferencia, [cruzamos las dos decisiones](joint-crossed.csv)
para ese par. Las filas intermedias son diagnósticas. Se muestra el acierto
balanceado por nota. Al cambiar la muestra pueden cambiar los evaluadores.

| Notas por tuit en entrenamiento | En evaluación | Pandemia | Elecciones |
|---|---|---:|---:|
| Todas | Todas | 70,70 % | 75,90 % |
| Todas | Una | 65,91 % | 68,83 % |
| Una | Todas | 80,75 % | 93,22 % |
| Una | Una | 77,99 % | 90,54 % |

El aumento aparece al cambiar el entrenamiento. Para aislar el efecto de
la predicción, [comparamos las dos particiones](joint-matched.csv) sobre
las mismas 40 personas con cobertura común y todas las notas puntuables
de ese panel. Tras alinear las etiquetas de los bandos, **solo dos personas
cambian de bando**. Con idénticos votos de prueba, el acierto pasa de 73,18 %
a 80,75 % en pandemia y de 77,59 % a 93,22 % en elecciones. Esas dos personas
aportan 19 de 208 votos en pandemia y 16 de 170 en elecciones, pero aparecen
en 17 de 53 y 15 de 41 notas respectivamente. En notas pequeñas, cambiar un
pronóstico afecta a varias parejas. Esto mide sensibilidad del estimador,
no cambios políticos de esas personas en el tiempo.

En [200 selecciones aleatorias](joint-selection.csv) de una nota por tuit
con igual probabilidad por nota, reentrenando cada vez, las medianas de
acierto son 76,98 % y 89,96 %. Los percentiles 5 y 95 son 72,83–80,18 %
y 87,05–91,35 %. Describen variación por selección de notas. No son
intervalos de confianza ni repeticiones independientes del contraste.

**Siguiente prueba.** En una muestra nueva, fijar la unidad de discusión
antes del análisis y medir la influencia de cada actor en el acierto.
Comparar ponderación uniforme por tuit con ponderación uniforme por nota,
conservando el panel y la evaluación. La muestra actual ya sirvió para
elegir el par y formular esta explicación.

## Reproducción

Desde la raíz, con el entorno de investigación activo, ejecutar

```bash
export OPENBLAS_NUM_THREADS=1
for sample in birdwatch one_note movies crossed
do
  python -m scripts.joint_transfer "$sample" > "docs/research/joint-$sample.csv"
done
python -m scripts.joint_selection > docs/research/joint-selection.csv
python -m scripts.joint_selection --matched > docs/research/joint-matched.csv
```

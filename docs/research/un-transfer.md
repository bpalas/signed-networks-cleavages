# C1 · ¿Los demás temas anticipan el acuerdo entre países?

## Protocolo fijado antes de calcular aciertos

El piloto previo usó 2000–2019. Reservamos 1995–1999 para una evaluación
histórica de la transferencia entre temas. Los conteos por tema eran conocidos.
Usamos 1980–1994 para desarrollo. Es una prueba retrospectiva en la misma fuente.

- En cada una de seis rondas, excluir un tema de las entradas y del ajuste de
  pesos. Conservar solo resoluciones con identificador y tema único, sin
  enmiendas ni votaciones parciales. Excluir identificadores repetidos.
  Usar sí y no, con ausencias y abstenciones sin puntuar.
- Estimador principal fijo. Sumar los proyectores de los ejes regularizados
  de los otros cinco temas actuales con igual peso. Estimar bandos por el
  signo del eje principal. Comparar con la suma de redes, con el eje del
  tema reservado en el quinquenio anterior y con una mezcla de proyectores
  actuales y anteriores. Para esa mezcla elegir el peso del pasado entre
  0, 0,25, 0,5 y 1 mediante exclusión de uno de los cinco temas disponibles
  en 1985–1989 y 1990–1994. Los empates favorecen menos pasado.
- Puntuar pares de países que votan en la misma resolución. Predecir acuerdo
  si están en el mismo bando. Promediar por igual la sensibilidad al acuerdo
  y al desacuerdo dentro de cada votación dividida y luego promediar por
  resolución. Registrar cobertura y ambos componentes. Comparar métodos en
  los mismos pares. La historia propia solo se usa como comparador.
- Permutar 1.999 veces las identidades de la predicción principal, primero
  libremente y luego dentro de estratos de participación y proporción de sí
  de los temas de entrada. Corregir los seis contrastes de cada familia con
  Holm al 5 %. Exigir evidencia en varios temas bajo ambos controles para
  sostener transferencia transversal. Examinar por separado el desempeño
  frente a la historia propia. El contraste estratificado no fija los márgenes
  exactos. Este ejercicio aborda C1 y deja la trayectoria temporal abierta.

### Ajuste de elegibilidad previo al cálculo

La primera ejecución se detuvo antes de calcular aciertos. Exigir ceros
explícitos en `amend` y `para` elimina todas las votaciones de 1985–1994.
Excluimos registros con un 1 en cualquiera de los campos y conservamos los
faltantes como desconocidos. No podemos garantizar que todos correspondan a
resoluciones completas. Se mantienen los demás filtros.

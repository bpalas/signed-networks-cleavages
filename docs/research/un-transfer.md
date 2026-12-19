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

## Resultado de 1995–1999

La partición estimada desde los cinco temas restantes predice acuerdo y
desacuerdo en los seis temas excluidos mejor que ambas permutaciones.
La historia propia tiene mayor acierto en cuatro de seis temas. Esto es
compatible con una división compartida que coexiste con dinámicas por tema.
Los contrastes son contra identidades permutadas. Las diferencias con la
historia son descriptivas.

| Tema excluido | Votos evaluables / elegibles | Cinco temas | Nulo estratificado | p ajustado del nulo estratificado | Historia propia | Minoría ≥ 5 |
|---|---:|---:|---:|---:|---:|---:|
| Colonialismo | 13/23 | 73,9 % | 65,6 % | 0,003 | 82,7 % | 0 |
| Desarme | 17/37 | 74,6 % | 55,2 % | 0,003 | 65,9 % | 7 |
| Desarrollo económico | 11/13 | 82,4 % | 67,3 % | 0,003 | 83,7 % | 1 |
| Derechos humanos | 39/42 | 65,6 % | 53,0 % | 0,003 | 70,6 % | 21 |
| Conflicto palestino | 45/50 | 72,9 % | 70,9 % | 0,003 | 78,8 % | 0 |
| Armas nucleares | 7/8 | 65,8 % | 54,9 % | 0,006 | 65,1 % | 1 |

La media simple entre temas fue 72,6 % (72,8 % para acuerdo y 72,3 % para
desacuerdo), frente a 50,0 % al permutar libremente, 61,1 % al estratificar,
67,5 % al sumar redes, 72,6 % al incorporar el pasado y 74,5 % con la
historia propia. Todos los p ajustados frente a permutación libre fueron 0,003.
Las 842.028 observaciones de pares en 132 votaciones comparten países y
resoluciones. La unidad permutada fue el país, sin tratar los pares como
réplicas independientes.

### Dos controles exploratorios posteriores

1. En 102 de 132 votaciones evaluadas, el bando minoritario de la votación
   tiene menos de cinco países en el panel. Con al menos cinco por lado quedan
   30 decisiones. En desarme el acierto es 97,7 % en siete y en derechos
   humanos 65,8 % en 21. En colonialismo y conflicto palestino no queda ninguna.
   No podemos generalizar el resultado a conflictos entre bloques grandes.
2. Clasificar por la frecuencia de sí en los cinco temas, asignando las
   frecuencias más bajas al grupo pequeño y conservando su tamaño estimado,
   alcanza 67,1 % en promedio (200 desempates aleatorios). Una propensión
   general a disentir explica parte de la predictibilidad. En el conflicto
   palestino la ventaja sobre el nulo estratificado es de solo 2,0 puntos.

**Nueva pregunta E5.** ¿Cuándo la transferencia refleja una minoría recurrente
y cuándo refleja dos coaliciones amplias? Evaluar en otra ventana con una
curva por tamaño de minoría y un nulo que conserve totales de voto por
país y resolución. Medir por separado la composición de los bandos y el
tamaño de las minorías de cada votación.

### Detalles para reproducir

Usamos [UN Votes](vote-replication.md) y las redes de productos de residuos
centrados por votación del piloto. Cada eje regularizado se normaliza a
longitud uno antes de formar el proyector. El signo del vector principal de
la suma determina los bandos. La mezcla suma proyectores previos multiplicados
por el peso elegido. Es una comparación de ejes independientes, sin imponer
igualdad mediante enlaces entre copias.

Cada país debe tener al menos 25 % de sí o no en cada tema de entrada tanto
en el quinquenio actual como en el anterior. Los paneles tienen 139–143 países.
Dentro del tema evaluado solo se puntúan pares con voto binario en resoluciones
que tienen acuerdo y desacuerdo. Si falta una predicción se concede medio
acierto. La historia cubrió todos los pares evaluados. La cobertura por tema
es la fracción de pares con voto binario que queda tras seleccionar el panel
y las resoluciones evaluables, entre 29,4 % y 63,3 %.

Los estratos combinan intervalos de diez puntos porcentuales de frecuencia de
sí entre votos binarios y participación binaria por debajo o a partir de 75 %.
Solo usan los cinco temas actuales de entrada. Aplicamos una misma reasignación
por país a todas las resoluciones del tema en cada réplica. Los p son de cola
superior con corrección de una réplica. La inferencia depende de que las
identidades sean intercambiables dentro de cada estrato. Es una predicción
contemporánea y no establece persistencia ni un clivaje completo bajo DF4.

[CSV con todos los indicadores](un-transfer.csv) · [Código](../../scripts/un_transfer.py)

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.un_transfer > docs/research/un-transfer.csv
```

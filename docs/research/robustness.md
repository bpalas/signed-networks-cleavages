# ¿Cuánto del aumento de alineación sobrevive al retirar un tema?

Una misma caída de dimensión efectiva puede corresponder a un cambio localizado
o a uno distribuido. Proponemos medir la robustez **del cambio** ante la pérdida
de una capa. La persistencia de la identidad de los bandos requiere otra prueba.

## Definición

En un panel fijo con $L\geq 3$ temas, sea $u_{it}$ el eje estimado del tema
$i$ en el período $t$, centrado y normalizado a longitud uno. Definimos

$$
A_t=\frac{1}{\binom{L}{2}}\sum_{i<j}(u_{it}^\top u_{jt})^2
=\frac{L/D_t-1}{L-1}.
$$

La igualdad se obtiene al separar los $L$ términos diagonales en la suma
de productos internos al cuadrado que define $1/D_t$. La escala de A va de
0 a 1 y es invariante al intercambio de bandos.

Para cada tema se calcula la ganancia al excluirlo de ambos períodos.
Los actores y los ejes de las demás capas permanecen fijos.

$$
G=A_1-A_0,\qquad G_{-i}=A_{1,-i}-A_{0,-i},\qquad R_1=\min_i G_{-i}.
$$

Cada par sobrevive en $L-2$ omisiones. Como
$L\binom{L-1}{2}=(L-2)\binom L2$, el promedio de las ganancias por omisión
es exactamente $G$. Por tanto $R_1\leq G$. Si solo cambia una capa,
excluirla deja ganancia cero, luego $R_1\leq 0$. En el modelo sin error,
un mínimo positivo descarta que el cambio se concentre en una única capa.
La recíproca falla porque varios cambios pueden compensarse.
Una rotación común que preserve los ángulos también deja $G=R_1=0$.

## Ejemplo con el mismo cambio agregado

Cada letra representa una partición balanceada ortogonal a las demás.
Cada posición corresponde al mismo tema en ambas ventanas.

| Escenario | Inicio | Final | Pares coincidentes | G | R₁ |
|---|---|---|---|---:|---:|
| Una capa | AAAABC | AAAAAC | 6 → 10 de 15 | 4/15 | 0 |
| Dos capas | AAABBB | AAAAAB | 6 → 10 de 15 | 4/15 | 2/10 |
| Estable | AAAABC | AAAABC | 6 → 6 de 15 | 0 | 0 |
| Rotación | AAABBB | CCCDDD | 6 → 6 de 15 | 0 | 0 |

## Prueba con observaciones imperfectas

Usamos 32 actores con particiones dadas por cuatro filas no constantes de
una matriz de Hadamard. Cada decisión replica los bandos de su tema con
inversiones independientes por actor. De los votos reconstruimos redes con
signo y estimamos los ejes regularizados como en la [réplica](vote-replication.md).
Cruzamos dos tasas de inversión y dos cantidades de decisiones por tema y período.

Para cada condición se simulan 500 paneles de calibración por control
(estable, rotación y una capa). Usamos el mayor de sus tres percentiles 95
empíricos de R₁ como umbral. Evaluamos en otros 500 paneles por escenario.
El umbral depende del diseño y su tasa de error puede superar el 5 %.
En total son 14.000 paneles, con semilla 401.

| Inversión | Decisiones | Detección con dos cambios | Falsa alarma con uno | Localización del cambio único |
|---|---:|---:|---:|---:|
| 20 % | 12 | 100 % | 6,0 % | 100 % |
| 20 % | 30 | 100 % | 7,2 % | 100 % |
| 35 % | 12 | 3,8 % | 3,0 % | 69,4 % |
| 35 % | 30 | 14,2 % | 3,0 % | 99,8 % |

Con 35 % de inversiones y 30 decisiones, el método localiza el único tema
que cambia en 499 de 500 paneles de ese escenario. En el escenario distribuido
detecta apenas 71 de 500. Son tareas distintas. Usar solo R₁ positivo daría
entre 45 % y 54,8 % de falsas alarmas cuando cambia un tema. Ningún control
estable o de rotación superó el umbral calibrado. Estas frecuencias dependen
de los patrones elegidos y no cubren todos los cambios de una o varias capas.

[Resultados por escenario](robustness.csv). Las columnas `positive` y
`detected` indican la frecuencia de R₁ positivo y de R₁ superior al umbral,
respectivamente. `localization` mide la frecuencia con que la capa que minimiza
la ganancia coincide con la única que cambió, cuando corresponde.

## Aplicación descriptiva

| Panel | Estimador | A inicial | A final | G | R₁ | Tema cuya omisión minimiza la ganancia |
|---|---|---:|---:|---:|---:|---|
| ONU | Regularizado | 0,420 | 0,517 | +0,097 | −0,053 | Conflicto palestino |
| ONU | Estándar | 0,387 | 0,504 | +0,117 | −0,074 | Conflicto palestino |
| Corte Suprema de EE. UU. | Regularizado | 0,837 | 0,968 | +0,131 | +0,094 | Primera Enmienda |
| Corte Suprema de EE. UU. | Estándar | 0,801 | 0,983 | +0,182 | +0,127 | Primera Enmienda |

En la Corte todas las omisiones conservan el aumento observado. En la ONU
una lo invierte. El tema identificado puede ser sensible al muestreo.
Los [contrastes temporales anteriores](vote-replication.md) no establecieron
un cambio significativo. No aplicamos los umbrales sintéticos a estos paneles
de 9 y 157 actores con tamaños de capa desiguales, ausencias y votos dependientes.

El próximo contraste debe preservar las máscaras de participación de cada
fuente y simular que solo una capa cambia, alternando cuál es. Conviene
comprobar si el peor caso permite detectar cambios distribuidos antes de
interpretar el signo de R₁ como evidencia.

## Reproducción

Desde la raíz con el paquete instalado, ejecutar
`OPENBLAS_NUM_THREADS=1 python -m scripts.robustness`.
Las primeras cinco líneas muestran los datos observados y el resto contiene el CSV.

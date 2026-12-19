# ¿Cuándo conviene sumar temas y cuándo seguir un tema en el tiempo?

Buscamos recuperar los bandos del primer tema en el último período. Con el mismo
presupuesto de 384 observaciones, la ventaja de sumar temas cambia de signo según
la persistencia de los bandos y cuántos temas comparten la división. Este piloto
mide recuperación en muestra finita. La [robustez del cambio](robustness.md)
pregunta algo distinto, si el aumento de alineación sobrevive a retirar una capa.

![Diferencia de recuperación entre tres temas actuales y tres períodos del primer tema](recovery.png)

## Modelo generativo

En 64 actores, tres temas y tres períodos, cada actor parte con etiqueta ±1
equiprobable. En cada paso la invierte independientemente con probabilidad
$(1-\rho)/2$. Los primeros $k$ temas comparten toda la trayectoria del primero.
Los demás siguen trayectorias independientes. Usamos $k$ de 1 a 3 y persistencia
$\rho$ de 0, 0,75 o 1. Con 0 se redibujan los bandos en cada paso.

Cada tema y período observa 128 pares distintos uniformes sin reemplazo
(grado medio 4). Los pares se pueden repetir entre redes. El signo observado es
el producto de las etiquetas de ambos extremos multiplicado por un error ±1
con probabilidad de inversión $\epsilon$ de 20, 30, 40 o 50 %. Es una variante
de bloques con signos ruidosos sobre topología independiente de los bandos.

## Una predicción para la señal media

Sea $Y$ el signo observado en un par y $Z$ el producto de sus etiquetas objetivo.
En un tema compartido con rezago $h$, cada extremo retiene una correlación
$\rho^h$ con su etiqueta actual. Por independencia entre extremos y del error,

$$
E[YZ]=(1-2\epsilon)\rho^{2h}.
$$

Un tema independiente aporta cero en esperanza. Por linealidad, al comparar
la media de $YZ$ entre las 384 observaciones de cada estrategia obtenemos

$$
S_{temas}-S_{tiempo}=\frac{1-2\epsilon}{3}
\left[k-(1+\rho^2+\rho^4)\right].
$$

Con dos temas alineados y error inferior a 50 %, las señales medias se igualan
en $\rho=\sqrt{(\sqrt{5}-1)/2}\approx0{,}786$. Esto compara el acuerdo
esperado de las aristas con una verdad conocida. La recuperación espectral
depende también de la dependencia entre observaciones y de ejes competidores.
En particular, para dos temas alineados, persistencia 0,75 y error 30 %, la
fórmula favorece levemente a los temas, pero la diferencia de recuperación
observada favorece al tiempo (−0,053 con error estándar 0,018). Este desacuerdo
motiva un barrido más fino de persistencia y tamaños de red.

## Experimento pareado

Sumamos adyacencias con signo antes de regularizar. En cada suma M usamos el
signo del vector propio principal de SMS, con S diagonal igual a la inversa
de la raíz del grado absoluto más su media. Los empates del primer valor propio
producen abstención y las coordenadas nulas puntúan cero. Evaluamos el
solapamiento absoluto con las etiquetas objetivo, $|\hat z^T z|/64$.
Un valor 1 representa recuperación perfecta salvo intercambio de bandos.
El azar también da valores positivos, alrededor de 0,10 con 64 etiquetas aleatorias.
El error de 50 % sirve como control sin información.

| Escenario con 30 % de inversión | Una red | Tres temas | Tres períodos | Nueve redes | Nueve con más peso reciente |
|---|---:|---:|---:|---:|---:|
| Un tema objetivo persistente, otros independientes | 0,267 | 0,153 | 0,666 | 0,236 | 0,207 |
| Tres temas alineados, bandos independientes entre períodos | 0,267 | 0,674 | 0,171 | 0,238 | 0,540 |
| Tres temas alineados, persistencia 0,75 | 0,267 | 0,674 | 0,386 | 0,728 | 0,810 |
| Tres temas alineados, persistencia 1 | 0,267 | 0,674 | 0,666 | 0,982 | 0,949 |

Con persistencia intermedia y alineación total, los pesos temporales fijos
1, 2 y 4 del período más antiguo al más reciente mejoran el promedio uniforme
en 0,082 (error estándar pareado 0,006). Con persistencia perfecta lo reducen
en 0,032 (0,003). Ambas estrategias usan las mismas 1.152 observaciones.
Con 40 % de error, alineación y persistencia perfectas, la recuperación pasa
de 0,133 en una red a 0,506 en nueve. Este contraste incluye más información.
Queda abierta la pregunta de si cada capa aislada es indetectable asintóticamente.

[CSV de las 36 condiciones](recovery.csv). Cada una tiene 200 réplicas.
Se reutilizan las mismas semillas entre condiciones y los mismos grafos entre
métodos dentro de cada réplica. Las columnas con sufijo `_se` son errores
estándar Monte Carlo y las diferencias se calculan dentro de réplica.
Las comparaciones son exploratorias. El diseño fija tamaño y grado, presupone
actores presentes y usa sumas de redes. Quedan pendientes un quiebre puntual,
ausencias y la comparación con la supra-Laplaciana con signo.

## Reproducción

Desde la raíz con el paquete instalado. El gráfico requiere Matplotlib adicional.

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.recovery > docs/research/recovery.csv
python -m scripts.plot_recovery
```

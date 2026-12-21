# De conflictos locales a un eje compartido

## Diseño previo al barrido

Extender el [piloto de recuperación](recovery.md) a alineación continua.
Tres capas de entrenamiento y dos nuevas de prueba por horizonte. Signos
binarios directos, sin votos proyectados. Cada actor tiene un bando común
equiprobable. Cada capa lo conserva con probabilidad $(1+q)/2$. Las aristas
de cada capa son una muestra uniforme sin reemplazo, de grado medio $d$.
Invertir el producto de los bandos locales con probabilidad $e$. Por paso
temporal, conservar el bando común con probabilidad $(1+\rho)/2$. Todas las
innovaciones son independientes entre actores. Las dos capas de cada horizonte
comparten la misma trayectoria común.

Estimar una única bipartición por el signo del primer vector propio de la
suma regularizada de las tres adyacencias de entrenamiento. Medir acierto
simple por arista con medio punto por abstención. Comparar con el eje común
verdadero y con copiar los bandos verdaderos de la primera capa. Estimar el
promedio de ambas pruebas y también su mínimo. Medir incertidumbre sobre
redes independientes. El acierto simple difiere del balanceado por objeto
de los [datos de votación](joint.md).

Probar n de 128 y 512, d de 2 y 6, e de 0,10 y 0,25, q desde 0 hasta 1 en
pasos de 0,1. Usar 100 réplicas por celda y horizontes 0, 1 y 3 con
persistencia 0,8. Para cada tamaño, grado y error, registrar el primer q
de la grilla que alcanza 55 % de acierto medio contemporáneo y se mantiene
por encima o igual en los valores mayores. Es un criterio operativo de
cinco puntos sobre azar, elegido para describir el barrido. Compararlo con
el límite del eje conocido y comprobar la ley de decaimiento temporal.

## Contraste auxiliar fijado antes de calcular la curva de la ONU

En los seis temas de las resoluciones completas de tema único de 1995–2019
usar cinco quinquenios. Para cada pareja de países calcular su producto
medio de votos binarios en cada tema y ventana. Conservar parejas con al
menos una votación conjunta en las 30 combinaciones y repetir con al menos
tres. Centrar cada vector de parejas y calcular la covarianza muestral media
entre temas distintos del primer quinquenio y del quinquenio a distancia h.
Calibrar la razón geométrica con h = 0 y 1, acotada a [0,1]. Predecir h = 2,
3 y 4 y comparar el error absoluto medio con mantener el valor de h = 1.
Es una comprobación descriptiva en datos ya explorados.

## Qué limita la transferencia

![Acierto en capas reservadas y covarianza entre temas de la ONU](emergence.png)

Sea $g_i$ el bando común inicial de un actor, independiente y simétrico en
$\{-1,1\}$. En cada paso se multiplica por un signo independiente de media
$\rho$. La etiqueta local en una capa nueva es el bando contemporáneo
multiplicado por un signo de media $q$. Ambos parámetros están entre 0 y 1.
El signo de la arista es el producto de las etiquetas locales multiplicado
por un error de media $\beta=1-2e$, con $0\le e\le 1/2$. Los errores de
arista son independientes. Los desvíos locales se redibujan en cada capa
y período. El parámetro $q$ es una correlación con el bando común. Entre
dos capas independientes de un período la correlación de etiquetas es $q^2$.

Fijemos el eje estimado $z$ con entradas ±1 o 0 para abstenciones. Para
un par distinto y una capa reservada a distancia $h$, el acierto con medio
punto por abstención es $(1+z_i z_j Y_{ij})/2$. Condicionalmente al eje
verdadero inicial y al entrenamiento, la esperanza de $Y_{ij}$ es
$\beta q^2\rho^{2h}g_i g_j$ porque cada extremo aporta $q\rho^h$.
Al promediar sobre pares uniformes y eliminar la diagonal obtenemos

$$
R=\frac{(z^\top g)^2-\sum_i z_i^2}{n(n-1)},\qquad
E[B_h\mid g,\text{entrenamiento}]
=\frac12+\frac{\beta}{2}q^2\rho^{2h}R .
$$

$R$ mide recuperación de relaciones entre pares, es invariante al invertir
los bandos y puede ser ligeramente negativo. El grado observado y el método
de estimación influyen en $R$. La expresión también vale para la media de
dos capas reservadas por linealidad. El mínimo entre ambas requiere estudiar
su distribución conjunta. Esta identidad se refiere a signos directos con
muestreo uniforme. No da el acierto balanceado de Birdwatch.

### Dos límites y una regla de comparación

1. Con el eje común conocido, $R=1$. Para lograr una ventaja esperada de
   $\delta>0$ sobre azar hace falta $\beta q^2\rho^{2h}\ge 2\delta$.
   Si falla, aumentar la densidad de entrenamiento jamás basta en este modelo.
2. Si solo hay tres capas de entrada, podemos dar a un estimador ideal sus
   etiquetas locales verdaderas, orientadas respecto al eje común. Con
   prior simétrico y errores locales independientes, la mayoría es óptima
   por actor. También lo es para pares porque la distribución posterior
   factoriza entre actores. Si $p=(1+q)/2$, su correlación con $g$ es
   $m=2[p^3+3p^2(1-p)]-1=(3q-q^3)/2$. Por independencia, $E[R]=m^2$.
   Conocer las etiquetas orientadas permite simular todas las aristas de
   entrenamiento. Por eso $\beta q^2\rho^{2h}m^2/2$ acota la ventaja
   esperada de cualquier estimador basado solo en esas aristas. Este
   segundo límite se aplica en promedio sobre entrenamientos.
3. Copiar los bandos verdaderos de una capa da $E[R]=q^2$. Un estimador
   combinado supera esta referencia en esperanza exactamente cuando
   $E[R]>q^2$, siempre que la señal de prueba sea positiva.

Con $q=0,8$, error del 25 % y horizonte cero, el límite con eje conocido es
66 %, el de las tres etiquetas orientadas es 64,26 % y copiar una capa da
60,24 %. Incluso con observaciones perfectas de los tres bandos locales se
pierde información sobre el bando común.

## Barrido de 8.800 redes simuladas

En la suma signada $M$ se usa el vector propio de mayor autovalor de
$SMS$, con $S_{ii}=1/\sqrt{d_i+\bar d}$ y $d_i=\sum_j |M_{ij}|$.
Las coordenadas menores que $10^{-9}$ en valor absoluto se abstienen.
Si los dos primeros autovalores difieren en menos de $10^{-9}$, se abstiene
todo el panel. Se reutilizan números aleatorios entre alineaciones y errores
para reducir variación al comparar. Cada celda tiene 100 réplicas independientes.
Las barras muestran ±1,96 errores estándar entre réplicas. Los horizontes
comparten entrenamiento. El [CSV completo](emergence.csv) incluye el mínimo
por réplica entre las dos capas y sus errores estándar.

| Grado por capa | Error | Primer q para 55 %, n = 128 | Primer q para 55 %, n = 512 | Acierto a q = 0,8 con n = 512 |
|---:|---:|---:|---:|---:|
| 2 | 10 % | 0,7 | 0,7 | 62,42 % |
| 6 | 10 % | 0,6 | 0,6 | 69,41 % |
| 2 | 25 % | 1,0 | 1,0 | 50,63 % |
| 6 | 25 % | 0,8 | 0,8 | 58,15 % |

El cruce coincide entre tamaños a la resolución de 0,1. Con grado 2,
error del 10 % y 512 actores, la media a $q=0,7$ es 55,31 % con error
estándar de 0,23 puntos. El cruce es incierto cerca del corte. El modelo
impone un eje desde el comienzo y varía su influencia de manera continua.
Este barrido mide recuperación finita. No demuestra una transición de fase
ni explica el origen social del eje.

Para 512 actores, grado 6, error del 10 % y $q=0,8$, el acierto pasa de
69,41 % a 62,50 % y 55,15 % a horizontes 0, 1 y 3. Con $\rho=0,8$ la
ventaja esperada retiene un 64 % por paso. En las 264 combinaciones de
parámetros y horizonte, la diferencia absoluta media entre acierto simulado
y esperanza condicional calculada con el $R$ observado es 0,17 puntos
porcentuales. Es una comprobación interna que utiliza el eje verdadero.

## La intensidad constante falla en las votaciones de la ONU

En el modelo, para dos temas distintos la covarianza entre sus signos
en una pareja es $C_{0h}=\beta^2 q^4\rho^{2h}$. Las innovaciones son
independientes, y los productos de bandos de parejas distintas tienen
covarianza cero incluso si comparten un extremo. Se obtiene la misma
esperanza al centrar sobre un soporte fijo de parejas y dividir por el
número de parejas menos uno. En la ONU usamos el producto medio de votos
compartidos por cada pareja como aproximación a un signo. Los votos de una
resolución inducen muchas relaciones dependientes y la participación puede
ser selectiva. La comparación examina la forma de la curva.

En [13.833 parejas de 169 países](emergence-un.csv), $C_{00}=0,0410$ y
$C_{01}=0,0513$. El aumento inicial ya excede lo permitido por el modelo
en esperanza. La estimación acotada de $\rho^2$ llega a 1. Anclada en
1995–1999, la predicción para los tres quinquenios desde 2005 tiene error
absoluto medio de 0,00896. Mantener el valor de 2000–2004 da 0,00192.
Con al menos tres votaciones compartidas por tema y quinquenio quedan
11.214 parejas. Los errores son 0,00918 y 0,00224 respectivamente.
Hay tres horizontes de evaluación y una única trayectoria, sin prueba
formal de rechazo.

**Diagnóstico posterior.** Si la intensidad $s_t=\beta_t q_t^2$ cambia
entre períodos, el modelo sugiere $C_{0h}=s_0 s_h\rho^{2h}$ y
$C_{hh}=s_h^2$. Así se puede examinar $C_{0h}/\sqrt{C_{00}C_{hh}}$.
En las cuatro ventanas posteriores vale 0,953, 0,958, 0,972 y 0,977.
La covarianza interna de cada ventana varía entre 0,041 y 0,072 incluyendo
la inicial. La normalización utiliza datos contemporáneos y puede exceder
uno en datos finitos. No constituye un pronóstico ni identifica por separado
el ruido y la alineación. Estos datos motivan probar si cambia la intensidad
de una división relativamente estable en otras redes.

## Reproducción

Desde la raíz, con el entorno de investigación y Matplotlib para la figura

~~~bash
export OPENBLAS_NUM_THREADS=1
python -m scripts.emergence > docs/research/emergence.csv
python -m scripts.emergence_un > docs/research/emergence-un.csv
python -m scripts.plot_emergence
~~~

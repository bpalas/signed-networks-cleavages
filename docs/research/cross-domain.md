# ¿Cuándo se transfiere una división entre capas?

## Diseño fijado antes de calcular el acierto en cine

Buscamos una regularidad estructural comparable entre dominios. Los mismos
actores responden a distintos objetos agrupados en categorías. Estimamos
una bipartición desde cinco categorías y predecimos si dos actores dan la
misma respuesta en la sexta. La unidad de predicción es una pareja en un
objeto reservado. La estadística promedia primero las dos clases de pares y
después los objetos. Mantenemos el [control condicional](margins.md) que
preserva participación, totales individuales y totales por objeto.

**Nuevo dominio.** MovieLens 1M de GroupLens. Se inspeccionó cobertura, sin
estimar los ejes. Los seis primeros géneros por volumen al asignar cada
película a su primera etiqueta son acción, aventura, comedia, crimen, drama
y terror. La asignación es operativa y puede depender del orden alfabético.
Exigimos al menos diez calificaciones de cada género por usuario, contando
también los neutros para elegir el panel. Codificamos 4–5 como favorable,
1–2 como desfavorable y 3 como indeterminado. Exigimos al menos 30 respuestas
binarias por película dentro del panel. Excluimos películas unánimes del
acierto. El muestreo selecciona usuarios activos, sin usar el sentido de sus
calificaciones para seleccionarlos. Solo se publican agregados.

**Comparación principal.** Repetir la transferencia contemporánea en las seis
exclusiones de cine. Aplicar Holm al 5 % por familia. Comparar con las
ventanas ya publicadas de ONU y Corte. Reportar diferencias frente al control,
incluso cuando sean pequeñas. Verificar sensibilidad con dos grupos disjuntos
de usuarios obtenidos por permutación de semilla 848 y mitades de igual
tamaño salvo redondeo, exigiendo 15 respuestas por película. Corregir las
doce comparaciones de mitades conjuntamente. Las mitades comparten películas.

**Hipótesis auxiliar.** Para cada exclusión, calcular la alineación cuadrática
media entre los cinco ejes de entrenamiento. Comparar su orden con el de la
ventaja condicional dentro de cada ventana mediante Spearman descriptivo.
Los seis casos no son independientes. Si la relación cambia de signo, la
alineación interna por sí sola no es una regla predictiva fiable.

El alcance es C1. La concentración temporal de las calificaciones y su carácter
voluntario impiden inferir persistencia o antagonismo social de esta comparación.

## Una relación exacta en el caso ideal

Sea $n$ par, al menos cuatro, y sean $L$ capas completas en los mismos
actores. En cada capa hay una bipartición perfectamente balanceada con etiquetas
$z_\ell$ en $\{-1,1\}^n$. El signo de un par es el producto de sus etiquetas.
Para dos capas sea $r_{ij}=z_i^\top z_j/n$. Denotamos por $A$ la media de
$r_{ij}^2$ sobre las parejas de capas distintas. Si predecimos los signos de
una capa elegida al azar copiando los signos de otra capa elegida al azar
sin reemplazo, el acierto balanceado medio es exactamente

$$
\overline{B}=\frac12+\frac{(n-1)A-1}{2(n-2)}.
$$

**Demostración.** Para dos capas definimos $X$ e $Y$ como sus signos en
una pareja uniforme de actores distintos. Por balance, ambas medias valen
$-1/(n-1)$. Al desarrollar el cuadrado del producto interno y retirar los
$n$ términos diagonales obtenemos $E[XY]=(nr_{ij}^2-1)/(n-1)$.
Como los signos tienen los mismos márgenes, el acierto balanceado es
$(1+\mathrm{corr}(X,Y))/2$. Sustituyendo y promediando resulta la expresión.
Si el tema excluido es uniforme y quedan al menos dos capas, la esperanza
de la alineación de las restantes también vale A por conteo de pares.
Esto describe una media sobre posibles objetivos. No ordena las dificultades
de las exclusiones individuales. Se comprobó la identidad por enumeración
para $n=4,6,8,10$ en [las pruebas](../../tests/test_cross_domain.py).

**Contraejemplo.** Cinco capas idénticas tienen alineación 1. Una sexta
idéntica se predice perfectamente. Si en cambio es ortogonal a las anteriores,
el predictor obtiene 0,25 con cuatro actores y se acerca a 0,5 al crecer
el panel. La alineación de entrenamiento es idéntica en ambos ejemplos.
Hace falta un supuesto sobre cómo se generan las capas nuevas. La expresión
ideal no estima el acierto de los proyectores con ruido, ausencias, grupos
desbalanceados ni ajuste por propensiones.

## Resultado empírico

![Comparación de la ventaja predictiva entre tres fuentes](cross-domain.png)

| Fuente | Categorías por ventanas | Red | Nulo condicional | Frecuencia individual | Ventaja de red sobre frecuencia |
|---|---:|---:|---:|---:|---:|
| Corte Suprema de EE. UU. | 6 × 2 | 65,41 % | 52,18 % | 52,42 % | +12,99 pp |
| Asamblea General de la ONU | 6 × 5 | 70,98 % | 69,25 % | 69,84 % | +1,14 pp |
| MovieLens 1M | 6 × 1 | 56,30 % | 55,95 % | 57,14 % | −0,84 pp |

Cada celda recibe igual peso en la media de su fuente. Las diferencias se
calculan antes del redondeo. La red es el consenso de proyectores de los cinco
ejes de entrenamiento. Los signos evaluados indican coincidencia en sí/no,
mayoría/disidencia o valoración favorable/desfavorable. Se comparan paneles
con tamaños, tasas de participación y mecanismos de selección diferentes.

**Dos controles con objetivos distintos.** El nulo condicional usa márgenes
del objeto de prueba para hacer inferencia, con 4.000 posiciones de la trayectoria
reversible por categoría. El segundo control se añadió después de ver el primer
resultado. Como diagnóstico, toma los dos tamaños de grupo predichos por la red.
Asigna al grupo con menor tasa media de respuestas positivas los actores con
las tasas individuales más bajas y conserva el tamaño. Solo usa las categorías
de entrenamiento y promedia 100 desempates. Esto aísla el valor de la
asignación de actores a tamaños fijos. La comparación es descriptiva.

### Cine como control fuera de la política

522 de los 6.040 usuarios cumplieron el requisito de actividad. De 1.673
películas elegibles, 1.667 tienen ambas clases de pares. Con los cinco géneros
de entrada se obtiene una ventaja pequeña sobre el nulo. La regla de frecuencia
coincide con la asignación de la red en el 85,5 % de los usuarios en promedio
y obtiene mayor acierto en cinco géneros. La señal puede reflejar en buena
medida qué usuarios califican con más generosidad.

| Género reservado | Películas evaluadas | Ventaja sobre el nulo (pp) | p de Holm | Ventaja sobre frecuencia (pp) |
|---|---:|---:|---:|---:|
| Acción | 385 | +0,22 | 0,02625 | +0,41 |
| Aventura | 89 | +0,76 | 0,00625 | −0,38 |
| Comedia | 553 | +0,39 | 0,00150 | −0,74 |
| Crimen | 67 | +0,23 | 0,14425 | −0,49 |
| Drama | 443 | +0,26 | 0,00625 | −1,63 |
| Terror | 130 | +0,27 | 0,03150 | −2,23 |

En las dos mitades de 261 usuarios, 2/6 y 0/6 géneros respectivamente superan
el contraste corregido. La ventaja media es positiva en ambas (+0,53 y
+0,26 pp). La reducción del tamaño también reduce potencia. La evidencia
actual es insuficiente para atribuir un clivaje persistente a estas preferencias.

### ¿Basta la alineación de las capas de entrada?

La correlación de rangos entre alineación de entrenamiento y ventaja frente
al nulo varía de −0,52 a +0,21 en la ONU, vale −0,60 en cada quinquenio de
la Corte y −0,14 en cine. Al quitar una capa discordante, las cinco restantes
pueden parecer muy alineadas justo cuando la capa excluida es difícil de
predecir. Las exclusiones comparten cuatro capas y cada correlación usa seis
puntos. Son diagnósticos descriptivos. No respaldan una relación monótona
general entre alineación interna y ganancia de una exclusión específica.

**Pregunta para replicar.** ¿Predice mejor la red cuando las mismas coaliciones
coinciden a través de temas, pero se alternan en la posición favorable?
La [simulación de orientación](margins.md) muestra un mecanismo posible.
En un nuevo dominio con decisiones repetidas, medirlo en entrenamiento,
reservar categorías y fechas, y exigir ventaja sobre ambos controles.
Separar la magnitud, la incertidumbre y la continuidad temporal. El tamaño de
las ventajas de tres fuentes no constituye una ley universal. El carácter
antagónico y la estabilidad de las posiciones requieren pruebas propias.

## Fuentes y reproducción

- [ONU y Corte](vote-replication.md). Se reutilizan las filas contemporáneas
  de [márgenes](margins.csv). La réplica judicial rezagada queda fuera de esta
  comparación contemporánea.
- [GroupLens, MovieLens 1M](https://grouplens.org/datasets/movielens/1m/),
  [copia de investigación fijada y licencia](https://github.com/wesm/pydata-book/blob/a892791ce5a3831134cfa2989033ecbb9289f1ea/datasets/movielens/README).
  El acceso directo a la descarga original devolvió 403. Se verifica SHA-256
  de ambos archivos de la copia. No se redistribuyen los datos. Al publicar
  se debe reconocer a GroupLens y enviarles una copia del trabajo según
  las condiciones del conjunto. Referencia de los conjuntos MovieLens,
  [Harper y Konstan (2015)](https://doi.org/10.1145/2827872).

Desde la raíz, con el paquete instalado y Matplotlib para la figura.

```bash
export OPENBLAS_NUM_THREADS=1
python -m scripts.genre_transfer > docs/research/genres.csv
python -m scripts.domain_comparison
python -m scripts.plot_domains
```

[Resultados de cine](genres.csv) · [Exclusiones](domain-layers.csv) ·
[Ventanas](domain-summary.csv) · [Frecuencia individual](rate-baseline.csv)

# Definición de clivaje · propuesta

**Estado.** Propuesta del 28 de diciembre de 2026, posterior a los pilotos y evaluada con votos simulados sobre márgenes reales. No reemplaza todavía la [especificación](../spec.md).

## La idea

Un clivaje es **una misma división** que separa a las personas más de lo que explican sus tendencias a votar sí, y que reaparece en varios temas y períodos. Hay que medir por separado **cuánta** división hay y **cuál** es.

## Objeto

Para cada capa $a=(k,t)$, tema y período, sea $x$ la tabla de votos y $r$ su residuo frente a un modelo con un efecto por persona y otro por decisión. Sea $\mathcal N_a$ la distribución uniforme sobre las tablas con la misma participación y los mismos márgenes. El **exceso de coincidencia** de cada pareja es

$$
E_a(i,j)=\frac{\sum_e r_{ie}r_{je}-\mathbb E_{\mathcal N_a}\big[\sum_e r_{ie}r_{je}\big]}{V_a(i,j)},\qquad i\ne j,
$$

donde $V_a(i,j)$ es la varianza de esa suma en $\mathcal N_a$: cuánto puede moverse la pareja sin cambiar los márgenes. Al reunir varios temas o períodos se suman sus numeradores y sus varianzas, y **cada tabla conserva sus propios márgenes**. Si se juntaran antes, una tendencia a votar sí que cambia con el tema parecería una división. Con un peso común por pareja, $\langle A,B\rangle=\sum_{i<j}w_{ij}A_{ij}B_{ij}$. Entonces

$$
\varphi_a^2=\langle E_a,E_a\rangle \;\;\text{(fuerza)},\qquad
\kappa_{ab}=\frac{\langle E_a,E_b\rangle}{\varphi_a\varphi_b}\;\;\text{(parecido)}.
$$

## Definición

Una división $z\in\{-1,1\}^n$ es un **clivaje de nivel $(\delta,\kappa_0)$ sobre un alcance** $S$ de temas y períodos si

1. **Antagonismo.** $\varphi_a>\delta$ en cada capa de $S$, y $E_a$ es positivo dentro de los bandos de $z$ y negativo entre ellos.
2. **Transversalidad.** $\kappa_{ab}\ge\kappa_0$ entre temas distintos del mismo período.
3. **Persistencia.** $\kappa_{ab}\ge\kappa_0$ entre períodos.

$S$ contiene al menos dos temas y dos períodos. El **anclaje** en grupos externos se informa aparte. Si alguna fuerza no se distingue de cero, el parecido no existe y la respuesta es **indeterminado**.

**Varias divisiones.** Con $L$ capas, $d=L^2/\sum_{ab}\kappa_{ab}^2$ resume cuántas divisiones distintas hay. Vale 1 si todas coinciden y $L$ si ninguna se parece.

## Por qué separa las dos cosas

**Proposición.** Si $E_a=\varphi_a\,uu^\top$ y $E_b=\varphi_b\,ww^\top$, con $u$ y $w$ centrados y de norma uno, entonces $\kappa_{ab}=(u^\top w)^2$ y no depende de las fuerzas.

*Prueba.* $\langle uu^\top,ww^\top\rangle=(u^\top w)^2$ y cada norma vale 1, así que $\varphi_a\varphi_b$ se cancela. Es exacta con la diagonal incluida y pesos iguales. Sin diagonal es una aproximación que mejora con $n$. $\square$

**Corolario, giro o cambio de peso.** Sean $u\perp w$. Si la historia mezcla las dos divisiones con pesos 80/20 y el futuro con 20/80, $\kappa=0{,}32/0{,}68\approx0{,}47$. Con un giro completo, $\kappa=0$. Sin cambio, $\kappa=1$.

**Estimación.** La fuerza se calcula multiplicando solo decisiones distintas, y se le resta su media en tablas con los mismos márgenes. Su valor p sale del lugar que ocupa la tabla observada entre 39 tablas de una cadena reversible en la que entra en una posición al azar. Es exacto si $\mathcal N_a$ es cierta, aunque la cadena se mezcle despacio. El cociente $\kappa$ no es insesgado y tiende a pasar de 1 con pocos votos.

**Regla.** Una fuerza está presente si $p\le0{,}05$, en lugar del umbral $\delta$ de la definición. Dos capas comparten división si $\kappa\ge\kappa_0=0{,}5$. Si falta alguna fuerza, la respuesta es indeterminado.

## Evidencia

[Estudio 14](../studies/definition/README.md), con la regla fijada antes de evaluarla. [Código](../../python/signed_roles/division.py) y [pruebas](../../tests/test_division.py).

| | Transversalidad | Persistencia |
|---|---|---|
| **Corte** | Acierta en el 98 % de los casos decididos, y decide el 45 % | Acierta en más del 93 % y decide el 86 % o más |
| **ONU** | No funciona: decide un 3 % o menos | Acierta en el 99 %, pero decide solo el 16 % de los giros |

En los votos de la Corte ya explorados, los seis temas comparten una misma división en la historia que termina en 1999. En la que termina en 2011 ocurre lo mismo en todas las comparaciones que se pueden decidir.

## Lo que falta

- **Quiénes forman cada bando.** El código mide fuerza y parecido, pero aún no estima $z$ ni comprueba que haya coincidencia dentro de los bandos y rechazo entre ellos (condición 1).
- **Dependencia.** Si las votaciones están encadenadas, la fuerza se infla. Hay que tomar el caso o el procedimiento completo como unidad.
- **Más de dos bandos y solapes intermedios.** Solo se probaron dos bandos y divisiones casi ortogonales.
- **El umbral 0,5** es una convención. Separa bien los casos extremos y deja pasar el 12 % de los cambios de peso 80/20.
- **Alcance.** Falta la regla que convierte las comparaciones por pareja en un alcance $S$, con corrección por comparaciones múltiples.

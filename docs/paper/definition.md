# Estudio 14 · Fuerza y semejanza entre capas

**Estado.** Propuesta del 28 de diciembre de 2026, posterior a los pilotos y evaluada con votos simulados sobre márgenes reales. No reemplaza todavía la [especificación](../spec.md).

Esta página conserva la propuesta original. El [estudio 15A](mathematical-properties.md) introduce un criterio distinto para comprobar la identidad exacta de una partición. Mantener ambas mediciones permite averiguar cuándo cambia la composición pese a una semejanza alta.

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

$S$ contiene al menos dos temas y dos períodos. El **anclaje** en grupos externos se informa aparte. Si alguna fuerza poblacional es cero, el parecido queda indefinido. Cuando los datos no permiten distinguirla de cero, el veredicto es **indeterminado**. Las parejas con varianza nula no identifican el cociente y se excluyen del soporte común.

**Varias divisiones.** Con $L$ capas, $d=L^2/\sum_{ab}\kappa_{ab}^2$ resume cuántas divisiones distintas hay. Con un único espacio de parejas, pesos fijos compartidos y fuerzas positivas, vale 1 si todas coinciden y $L$ si son mutuamente ortogonales. Este resumen de semejanzas de matrices difiere de la dimensión de proyectores de ejes de la [especificación](../spec.md). No sustituir en él los cocientes estimados si los pesos o el soporte cambian por comparación.

## Por qué separa las dos cosas

**Caso ideal con diagonal.** Para $E_a=c_a uu^\top$ y $E_b=c_b ww^\top$, coeficientes positivos y vectores centrados de norma uno, el coseno de Frobenius de las matrices completas es $(u^\top w)^2$. La traza del producto es $c_a c_b(u^\top w)^2$ y las normas son $c_a$ y $c_b$. Los coeficientes se cancelan.

**Sin diagonal.** Con pesos uniformes sobre $i<j$ y las mismas matrices, al restar los términos diagonales del producto y de ambas normas resulta exactamente

$$
\kappa_{ab}=\frac{(u^\top w)^2-\sum_i u_i^2 w_i^2}
{\sqrt{(1-\sum_i u_i^4)(1-\sum_i w_i^4)}}.
$$

El factor 1/2 de tomar cada pareja una vez se cancela. Con cuatro actores y los vectores ortogonales del [ejemplo](../research/cleavage.md), la semejanza vale −1/3 entre parejas y cero con diagonal. La corrección se atenúa si las cuartas potencias suman poco, por ejemplo si ninguna posición concentra masa. Aumentar el panel por sí solo no lo garantiza. La [prueba numérica](../../tests/test_division.py) ilustra el caso.

**Giro o cambio de peso.** Para dos proyectores ortogonales completos, cambiar la mezcla de 80/20 a 20/80 da un coseno de $0{,}32/0{,}68\approx0{,}47$. Con giro completo vale cero y sin cambio vale uno. Estas referencias son algebraicas. Los pesos y la exclusión de la diagonal alteran esos valores.

**Estimación.** El [código](../../python/signed_roles/division.py) centra los productos por pareja y estima la varianza de su suma en las tablas simuladas. Exige al menos tres parejas con varianza mayor que 0,02 en ambas capas, y usa pesos proporcionales al inverso de la suma de las dos varianzas inversas. Resta las contribuciones de una misma decisión al estimar la fuerza al cuadrado. Por la corrección de ruido el cociente estimado puede superar uno. No es un porcentaje de personas.

**Regla exploratoria.** La fuerza estimada al cuadrado debe ser positiva y su p unilateral como máximo 0,05. El umbral de parecido 0,5 se aplica solo si ambas fuerzas cumplen esa condición. Esta es una regla de detección. No estima todavía un umbral sustantivo $\delta$ ni contrasta los signos de una partición común. El [estudio 14](../studies/definition/README.md) distingue el cálculo histórico de la revisión del muestreo.

## Evidencia

[Estudio 14](../studies/definition/README.md), con la regla fijada antes de evaluarla. [Código](../../python/signed_roles/division.py) y [pruebas](../../tests/test_division.py).

| | Transversalidad | Persistencia |
|---|---|---|
| **Corte** | Detecta el 98 % de los casos iguales decididos y decide el 45 % de los iguales | Entre decididos, detecta el 100 % de los iguales y el 94 % de los distintos |
| **ONU** | Decide un 3 % o menos | Detecta el 99 % de los iguales decididos. Solo decide el 16 % de los giros |

En los votos de la Corte ya explorados, las 15 comparaciones históricas reciben el veredicto «misma» en el corte de 1999. En la que termina en 2011 ocurre lo mismo en todas las comparaciones que se pueden decidir.

## Límites del estudio 14

- **Quiénes forman cada bando.** El código del estudio 14 mide fuerza y parecido, pero no estima $z$ ni comprueba que haya coincidencia dentro de los bandos y rechazo entre ellos (condición 1).
- **Dependencia.** Si las votaciones están encadenadas, la fuerza se infla. Hay que tomar el caso o el procedimiento completo como unidad.
- **Más de dos bandos y solapes intermedios.** Solo se probaron dos bandos y divisiones casi ortogonales.
- **El umbral 0,5** es una convención. Separa bien los casos extremos y deja pasar el 12 % de los cambios de peso 80/20.
- **Alcance.** Falta la regla que convierte las comparaciones por pareja en un alcance $S$, con corrección por comparaciones múltiples.

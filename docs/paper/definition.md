# Definición de clivaje · propuesta

**Estado.** Propuesta del 28 de diciembre de 2026, posterior a los pilotos y probada solo con votos simulados. No reemplaza todavía la [especificación](../spec.md).

## La idea

Un clivaje es **una misma división** que separa a las personas más de lo que explican sus tendencias a votar sí, y que reaparece en varios temas y períodos. Hay que medir por separado **cuánta** división hay y **cuál** es.

## Objeto

Para cada capa $a=(k,t)$, tema y período, sea $x$ la tabla de votos y $r$ su residuo frente a un modelo con un efecto por persona y otro por decisión. Sea $\mathcal N$ la distribución uniforme sobre las tablas con la misma participación y los mismos márgenes. El **exceso de coincidencia** de cada pareja es

$$
E_a(i,j)=\frac{\sum_e r_{ie}r_{je}-\mathbb E_{\mathcal N}\big[\sum_e r_{ie}r_{je}\big]}{I_a(i,j)},\qquad i\ne j,
$$

donde $I_a(i,j)$ es la información que aporta la capa sobre esa pareja. Con un peso común por pareja, $\langle A,B\rangle=\sum_{i<j}w_{ij}A_{ij}B_{ij}$. Entonces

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

**Estimación sin ruido propio.** Las decisiones de cada capa se reparten al azar en dos mitades. $\varphi_a^2$ se estima multiplicando una mitad por la otra, nunca una por sí misma. Si las decisiones son independientes dados los márgenes, el valor esperado bajo $\mathcal N$ es cero. El cociente $\kappa$ no es insesgado en muestras finitas.

## Primera prueba

[Código](../../scripts/studies/division_trial.py), [pruebas](../../tests/test_division_trial.py) y [resultados](../studies/definition/). Votos simulados con la participación y los márgenes reales. Mediana y rango del 10 al 90 % del parecido entre origen y período siguiente, en la Corte de 1999 con $\theta=4$ y 16 réplicas:

| Caso | Teoría | Parecido nuevo | Memoria anterior |
|---|---:|---:|---:|
| Misma división | 1 | 1,00 (0,98 a 1,02) | 0,98 |
| Cambio de peso | 0,47 | 0,47 (0,38 a 0,55) | 0,03 |
| Giro | 0 | −0,06 (−0,12 a −0,03) | 0,01 |
| Sin división | no existe | se abstiene en 16 de 16 | 0,18 |

La memoria anterior confunde el giro con el cambio de peso, y la nueva los separa. En 2011 el resultado es similar, con más dispersión en el cambio de peso (0,19 a 0,79).

**En la ONU sirve a medias.** Con el origen 2004, el parecido da 0,97 si la división sigue igual y 0,05 si gira, pero se abstiene en 4 de 10 giros. La memoria anterior da 0,81 **incluso sin ninguna división**: allí un valor alto refleja los márgenes. Con el origen 2014 se abstiene en la mayoría de los casos.

**Con votos reales ya explorados**, el parecido entre origen y período siguiente es 0,99 y 1,00 en la Corte, y 0,97 y 0,98 en la ONU. Es descriptivo.

## Lo que todavía no funciona

- **Transversalidad.** Entre temas sueltos el parecido debería valer 1 y sale entre 0,57 y 0,84 en la Corte, y cerca de 0 en la ONU. Hay pocos votos por tema. Con la medida actual no se puede afirmar ni descartar la condición 2.
- **Umbrales.** $\delta$ se tomó como el máximo de 16 simulaciones sin división (10 en la ONU). $\kappa_0$ no está fijado.
- **Abstención desigual.** En la ONU se abstiene más ante un giro que ante una división estable, lo que puede sesgar las comparaciones.
- **Dependencia.** Si las votaciones están encadenadas, las dos mitades comparten ruido y la fuerza se infla. Hay que repartir procedimientos o casos completos.

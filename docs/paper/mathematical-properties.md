# Estudio 15A · Identidad y robustez de una división en redes signadas

**Propuesta matemática.** Un clivaje estructural estricto es una división en dos bandos que se mantienen cohesionados y enfrentados en cada tema y período estudiados. Exigimos que en cada capa esa misma división explique los signos mejor que cualquier otra asignación de los actores.

El [estudio 14](definition.md) mide la intensidad y la semejanza de las capas. Aquí preguntamos **quiénes forman los bandos**. Una semejanza alta puede coexistir con un intercambio de integrantes. La versión estricta exige identidad en un panel fijo. La continuidad de un núcleo con recambio, el anclaje en grupos externos y la capacidad predictiva requieren pruebas propias.

## Panel y signo de las relaciones

Sea $V$ el panel común de actores. El alcance $S=K\times T$ incluye todas las combinaciones de al menos dos temas y dos períodos. Para cada capa $a=(k,t)$ usamos una matriz poblacional simétrica $D^a$ en una escala común, con una entrada identificable por cada pareja $i<j$. La diagonal queda fuera. El signo positivo indica mayor acuerdo o apoyo del esperado bajo una referencia explícita y el negativo indica lo contrario.

- **Proyección de votos.** Una opción es la diferencia entre la probabilidad de acuerdo observada en la población y la del modelo nulo, ambas condicionadas a que los dos actores voten. El nulo puede conservar la participación y los totales por actor y por decisión en esa capa. La matriz $E$ del estudio 14 usa productos residuales y una normalización por varianza. Cambiar la escala o los pesos puede cambiar el óptimo y su margen.
- **Red signada directa.** El apoyo o rechazo se observa en una interacción. Hay que precisar qué oportunidades de interacción cuentan, cómo se agregan las direcciones y qué actividad preserva el nulo. Una pareja sin observaciones queda sin identificar. Asignarle un rechazo o un cero introduciría información artificial.

## Criterio poblacional

Una partición $[z]=\{z,-z\}$ asigna a cada actor un signo $z_i\in\{-1,+1\}$. Invertir todas las etiquetas conserva la partición. Cada bando $V_s=\{i\in V:z_i=s\}$ debe tener al menos dos actores. Para $s\in\{-1,+1\}$ medimos la cohesión de cada bando y la oposición entre ambos mediante

$$
I_{a,s}(z)=\frac{\sum_{i<j,\ i,j\in V_s}D^a_{ij}}{\binom{|V_s|}{2}},
\qquad
B_a(z)=-\frac{\sum_{i\in V_+,\,j\in V_-}D^a_{ij}}{|V_+||V_-|}.
$$

Para cualquier asignación $v\in\{-1,+1\}^{|V|}$ empleamos la puntuación de balance estructural ponderado

$$
F_a(v)=\sum_{i<j}D^a_{ij}v_i v_j.
$$

Sea $U$ un subconjunto propio y no vacío de $V$. Escribimos $z^U$ para la asignación que cambia de lado a todos los miembros de $U$, y $\partial U$ para las parejas con un solo extremo en $U$. La menor ventaja de la partición por pareja que cambia de relación es

$$
G_a(z)=\min_{\varnothing\ne U\subsetneq V}
\frac{1}{|\partial U|}\sum_{\{i,j\}\in\partial U}D^a_{ij}z_i z_j.
$$

**Definición.** Fijado un margen mínimo $\delta\ge 0$, existe un clivaje estructural estricto en $(V,S)$ si hay una misma partición admisible $[z]$ tal que

$$
m_D(z;S)=\min_{a\in S}\min\{I_{a,+}(z),I_{a,-}(z),G_a(z)\}>\delta.
$$

Así, la capa más débil determina el alcance respaldado. Conviene informar la partición, el panel, las medias de cada bando, la oposición y el corte crítico de cada capa. El margen por sí solo oculta qué condición limita la conclusión.

## Por qué basta examinar cortes

Al mover $U$ cambian de signo exactamente los productos correspondientes a $\partial U$. Se sigue que

$$
F_a(z)-F_a(z^U)=2\sum_{\{i,j\}\in\partial U}D^a_{ij}z_i z_j.
$$

Toda asignación fuera de $[z]$ se obtiene con uno de estos movimientos. **$G_a(z)>0$ equivale a que $[z]$ sea el único máximo de $F_a$ salvo la orientación.** Si $G_a(z)=0$, hay empate en el máximo. Si es negativo, alguna reasignación mejora la puntuación. Los rivales incluyen grupos de un solo actor e incluso la asignación de todos al mismo lado.

En particular, elegir $U=V_+$ da exactamente $B_a(z)$ en la media del corte. Por ello $G_a(z)\le B_a(z)$ y el criterio exige oposición. La cohesión necesita sus dos medias explícitas. Por ejemplo, con dos bandos de dos actores, asignar $+1$ a una relación interna, $-0{,}1$ a la otra y $-1$ a todas las relaciones cruzadas deja cada corte con suma firmada positiva, aunque el segundo bando carece de cohesión.

## Qué significa robustez

Mantengamos fijos $z$, el panel y el alcance. Si dos colecciones de matrices cumplen $\max_{a,i<j}|D^a_{ij}-\widetilde D^a_{ij}|\le\varepsilon$, cada media interna y cada media firmada de corte cambian como máximo en $\varepsilon$. Tomar el mínimo conserva esa cota, incluso si cambia el corte crítico. Por tanto

$$
|m_D(z;S)-m_{\widetilde D}(z;S)|\le\varepsilon.
$$

Si $m_D(z;S)>\delta+\varepsilon$, la partición sigue satisfaciendo el criterio ante cualquier perturbación de ese tamaño. La garantía se refiere a los valores de las matrices con el candidato congelado. Cambiar quién participa, volver a seleccionar el panel o volver a ajustar el candidato plantea preguntas distintas.

Para hacer inferencia se necesitaría, por ejemplo, una cota simultánea válida de error $\varepsilon$ sobre todas las entradas y capas estimadas. En el suceso cubierto por esa cota, $m_{\widehat D}(z;S)-\varepsilon>\delta$ implica $m_D(z;S)>\delta$. La tolerancia del prototipo expresa un presupuesto de perturbación para $\delta=0$. Su calibración estadística y el tratamiento de la dependencia entre decisiones siguen pendientes.

## Contraejemplo de dieciséis actores

En dos temas y dos períodos, tomemos dos bandos de ocho personas. En el primer período las dos capas ideales tienen $D^a_{ij}=z_i z_j$. En el segundo período intercambiamos una persona de cada bando y usamos los productos de las nuevas posiciones en ambos temas. La intensidad por capa se conserva.

Cambian de signo $2\cdot14=28$ de las 120 parejas. El coseno entre las matrices sin diagonal y con pesos uniformes vale

$$
\kappa=1-\frac{2\cdot28}{120}=\frac{8}{15}>0{,}5.
$$

En el segundo período, al evaluar los **bandos originales**, cada uno conserva una media interna de $(21-7)/28=0{,}5$ y la oposición media es $(50-14)/64=0{,}5625$. Sin embargo, el corte de las dos personas intercambiadas contiene 28 términos firmados de valor $-1$. De ahí $G_a(z)=-1$. Este ejemplo separa semejanza e identidad incluso con promedios favorables y sin ruido.

La [implementación exacta](../../python/signed_roles/cleavage.py) considera $2^{|V|-1}$ asignaciones salvo signo y se limita a paneles completos de 4 a 16 actores. El [estudio sintético](../studies/cleavage/README.md) y su [protocolo](../studies/cleavage/protocol.md) evalúan el cálculo en casos conocidos. La evaluación empírica de esta definición queda abierta.

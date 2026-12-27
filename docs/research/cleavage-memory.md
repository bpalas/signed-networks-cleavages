# De la polaridad a la memoria predictiva de un clivaje

**Extensión de la [definición central](cleavage.md).** Un clivaje organiza varios conflictos mediante una misma división antagónica y persistente. La hipótesis adicional es que conocer esa división histórica mejora el pronóstico de signos futuros más allá de la información local y de grupo. Aquí definimos qué significa «más allá», en qué población se mide y qué lo haría imposible de evaluar.

La [definición DF4](../df4.md) conserva sus cuatro cláusulas y su implementación. Distinguimos el **anclaje** en grupos externos (Cl4) del **aporte incremental** condicionado a esos grupos. Un clivaje perfectamente anclado puede tener aporte incremental nulo. El piloto chileno evalúa pronósticos, sin otorgar un nuevo veredicto DF4.

## 1. Una división, varias oportunidades de refutarla

Sea $Y_{ij,k,t}\in\{-1,+1\}$ el signo observado entre actores distintos, en tema $k$ y período $t$. Cada pareja se cuenta una vez por tema y período, sin dirección. Se condiciona en que se observe una relación con signo definido. La formación de la relación es otra pregunta.

Antes de estimar, se reservan en bloque al menos dos temas $K$ y se fija un horizonte $h>0$. Para el origen $s$ se conservan dos grafos distintos.

- $A_s$ agrega los signos permitidos en la ventana de origen, sin los temas de $K$. La bipartición $z_s\in\{-1,0,1\}^n$ se calcula una vez y queda congelada. Un cero expresa abstención.
- $U_s$ es la unión binaria de las oportunidades de relación registradas hasta el cierre de $s$, incluidas las de temas reservados y los empates. Se usa **solo para excluir casos**. El predictor no recibe sus signos ni sus temas.

Para cada destino se evalúan parejas en

$$
\mathcal S_{s,k,h}=\{i<j:\ Y_{ij,k,s+h}\ \text{definido},\
U_{s,ij}=0,\ (U_s^2)_{ij}=0,\ z_{s,i}z_{s,j}\ne0\}.
$$

El producto $H_{ij}=z_{s,i}z_{s,j}$ es invariante al cambio simultáneo de etiquetas. Como $(U_s^2)_{ij}=\sum_v U_{s,iv}U_{s,vj}$ cuenta vecinos compartidos, la distancia histórica es al menos tres o infinita. En particular, $(A_s^2)_{ij}=0$. La implicación inversa falla cuando se cancelan caminos con signos opuestos. El intermediario puede estar fuera del panel. La ausencia se refiere a identificadores y registros desde el inicio de la observación.

El soporte para un control externo exige además etiquetas para ambos extremos a la fecha de corte. Los modelos rivales se comparan sobre las mismas filas. Reportamos pérdidas de cobertura antes de interpretar el rendimiento.

## 2. Definición operativa propuesta

Un **clivaje con memoria predictiva respecto de $X$** para $K,h$ y una población declarada debe satisfacer conjuntamente las condiciones siguientes.

1. **Antagonismo.** En el origen, la separación supera el nulo estructural de Cl1, con reestimación bajo el nulo y cobertura explícita.
2. **Alineación transferible y persistencia.** Un mismo eje de origen da mayor acierto balanceado que el control de asignación de bandos en *cada* tema reservado del destino. Se exige la orientación natural de H, acuerdo dentro y conflicto entre bandos. No se permite invertir el pronóstico por tema. La continuidad descriptiva de actores se reporta aparte.
3. **Valor incremental.** El predictor que añade H a los controles X reduce la pérdida fuera de muestra en cada celda elegible del alcance anunciado, con un margen práctico fijado previamente. Para decir «más allá de las afiliaciones», X debe contener afiliaciones fechadas y el contraste se hace en ese mismo soporte.
4. **Identificación.** El diseño debe tener cobertura, ambos signos, variación del control y potencia conjunta suficiente. Una celda indispensable sin soporte deja la afirmación conjunta indeterminada. Para hablar de clivaje *anclado* se exige además evidencia independiente de Cl4.

Estas condiciones precisan la afirmación predictiva. Conservamos también las medidas históricas de Cl2 y Cl3 para poder comparar con la tesis. Un resultado favorable aislado describe esa celda. Para afirmar persistencia durante varias transiciones exigimos la conjunción sobre todas las anunciadas. El [piloto](predictive-memory.md) aún no cumple esa conjunción.

## 3. De la polaridad al pronóstico

En la convención de [D1 y D6 de la tesis](https://github.com/bpalas/signed-cleavage-chile/blob/27402110f57128af474fdd7540a7601d5770e897/maths/derivations.md), se cuentan aristas no dirigidas una vez. En el soporte asignado, con $m$ aristas, la polaridad es $\sum_{i<j} A_{ij}z_i z_j=z^\top A z/2$. El acierto simple de una partición **fija** sobre una red de evaluación vale

$$
\mathrm{Align}=\tfrac12+\frac{1}{2m}\sum_{i<j}Y_{ij}H_{ij}.
$$

Para corregir el predominio de conflicto usamos $w_e=1/(2m_{Y_e})$, con $m_+,m_->0$. Así

$$
B=\mathrm{BA}=\tfrac12+\tfrac12\sum_e w_eY_eH_e.
$$

Sea $f$ la fracción positiva y $\pi$ la fracción pronosticada positiva. Si $a,b$ son las tasas de verdaderos y falsos positivos, $\pi=fa+(1-f)b$ y $2B-1=a-b$. Sustituyendo en $fa+(1-f)(1-b)$ obtenemos

$$
\mathrm{Align}-[f\pi+(1-f)(1-\pi)]=4f(1-f)(B-\tfrac12).
$$

El término entre corchetes es la esperanza al permutar signos sin restricciones con total fijo. No reemplaza el control por grados firmados. La igualdad muestra por qué un gran acierto bruto en una red casi unánime puede aportar poco.

### Extender la cobertura sin reestimar en el futuro

En el núcleo se toma el signo del vector líder de la adyacencia regularizada del [piloto](../../scripts/un_transfer.py), con el mismo umbral de cinco vecinos. Para un actor externo $i$ se maximiza su contribución a la polaridad respecto de los actores ya asignados $C$.

$$
\hat z_i=\operatorname{sign}\Big(\sum_{j\in C} A_{s,ij}z_j\Big),\qquad
\operatorname{sign}(0)=0.
$$

En efecto, ambas asignaciones producen polaridades opuestas de igual magnitud. Elegir el signo de la suma maximiza el término de frontera. Se conservan los lados del núcleo, se calcula una sola ronda simultánea y se omiten los empates. Esta decisión optimiza solo los vínculos hacia el núcleo, sin afirmar optimalidad para el grafo completo. La extensión puede incorporar señales débiles. Reportamos por separado sus denominadores y los del núcleo.

## 4. ¿Qué significa aportar información adicional?

Sea $D=(1+Y)/2$ el indicador de acuerdo, $X$ un resumen local y de afiliación previamente especificado. Todas las esperanzas siguientes son en el mismo soporte, para una celda fija. Definimos $\eta_0=E[D\mid X]$ y $\eta_1=E[D\mid X,H]$. La ganancia ideal en pérdida de Brier es

$$
M^*(X)=E[(D-\eta_0)^2-(D-\eta_1)^2]
      =E[(\eta_1-\eta_0)^2]\ge0.
$$

Para probarlo se expande $D-\eta_0=(D-\eta_1)+(\eta_1-\eta_0)$. El producto cruzado tiene esperanza cero al condicionar en $X,H$. Como D es binaria, la ganancia se anula exactamente cuando su probabilidad condicional no cambia al conocer H. Si X ya determina H, por ejemplo porque contiene el grafo completo y el algoritmo fijo, esta ganancia es necesariamente cero.

Para dos reglas aprendidas $p_0(X),p_1(X,H)$, fijas al evaluar, la misma expansión da

$$
M(p_0,p_1)=M^*(X)+E[(p_0-\eta_0)^2]-E[(p_1-\eta_1)^2].
$$

El efecto observado puede ser negativo. Una ganancia positiva puede reflejar que el eje facilita la aproximación de una función compleja. El estimando empírico es la media pareada de las diferencias de pérdidas. No equivale a causalidad ni demuestra que una partición binaria sea la única representación posible.

Para una familia fijada de celdas $F$, la hipótesis fuerte es $\min_{c\in F}(M_c-\delta_c)>0$. Si cada celda tiene una prueba válida de $M_c\le\delta_c$, el máximo de sus valores p es válido para la conjunción. Bajo la nula al menos una celda satisface su nula y el evento de rechazar todas está contenido en el de rechazar esa celda. Entre varias familias predefinidas puede usarse Holm. Las permutaciones de bandos responden a otra nula y los rangos descriptivos del piloto no constituyen tales pruebas.

## 5. Por qué puede existir memoria a distancia tres

Considérese un árbol fijo, con signos latentes $g_i$ independientes y simétricos. Cada arista observada tiene signo $g_i g_j\epsilon_{ij}$, con ruidos independientes de media $\eta\in[0,1]$. Siguiendo el [modelo de alineación continua](emergence.md), cada extremo acumula una deriva independiente de media $\rho^h$ y un desvío temático de media $q_k$. El error final de arista tiene media $\beta_k$. Toda innovación es independiente de los signos iniciales y del error del entrenamiento.

Para la pareja a distancia $d\ge3$, sea $P$ el producto de los signos en su camino. Cada signo latente interior aparece dos veces, de modo que $P=g_i g_j\prod_{e\in camino}\epsilon_e$. Denotemos $r=\beta_k q_k^2\rho^{2h}\eta^d$. Entonces

$$
E[Y P]=r,\qquad
\Pr(Y=P)=\tfrac{1+r}{2},\qquad
M^*(X_{\rm topología};P)=\tfrac{r^2}{4}.
$$

En efecto, por simetría Y y P son marginalmente equiprobables. Sus dos medias y su correlación determinan la tabla conjunta, con $E[D\mid P]=(1+rP)/2$. Sin signos, el grafo fijo solo da $1/2$. En un árbol conectado sin ruido de origen, el producto del camino coincide con el producto de una bipartición perfectamente balanceada. Con ruido, un camino corto por sí solo puede predecir. Por eso comparamos también con $(A_s^3)_{ij}$.

**Contraejemplo.** En componentes desconectadas, invertir todos los signos latentes de una sola componente deja el entrenamiento inalterado y cambia el signo esperado de una relación cruzada. Bajo estas simetrías y sin ancla externa, esa relación tiene probabilidad de acuerdo $1/2$. La ausencia de vecinos comunes no garantiza información global recuperable. La fórmula del árbol tampoco es una ley de la prensa chilena ni una garantía del estimador espectral.

## 6. ¿Qué cambió al mover los bandos?

Sean $z_0,z_1$ dos particiones en el mismo panel asignado y $B_{st}$ el acierto balanceado del eje $s$ en la evaluación $t$. El conjunto $D_\times$ de predicciones distintas es exactamente el corte entre quienes cambian de lado y quienes lo conservan, pues $H_{0,ij}H_{1,ij}=(z_{0,i}z_{1,i})(z_{0,j}z_{1,j})$. Invertir todas las etiquetas de un eje conserva ese corte. Si $E_t$ son los errores del eje contemporáneo,

$$
B_{tt}-B_{1-t,t}=w_t(D_\times)-2w_t(D_\times\cap E_t).
$$

Fuera del corte las predicciones coinciden. Dentro, exactamente una acierta. De ahí se obtiene para la [ganancia simétrica del PR 12](https://github.com/bpalas/signed-networks-cleavages/blob/ba25177caf5de2ad60025f6e8842bdea000f51d1/docs/research/axis-continuity.md)

$$
G=\tfrac12(B_{00}-B_{10}+B_{11}-B_{01}),\qquad
|G|\le\tfrac12[w_0(D_\times)+w_1(D_\times)].
$$

Si se ponderan uniformemente todas las parejas distintas de $n$ actores y la fracción que conserva lado es $a$, el corte ocupa $2na(1-a)/(n-1)$ del total. La prensa observa solo algunas parejas y BA repondera por signo. Por eso la continuidad de actores por sí sola no determina G. Esta descomposición es retrospectiva y requiere soporte común. No interviene en el cálculo del pronóstico congelado.

[Pruebas ejecutables](../../tests/test_predictive_memory.py) verifican las identidades de alineación y del corte, la enumeración exacta de la cadena de tres aristas y la invariancia a invertir los bandos.

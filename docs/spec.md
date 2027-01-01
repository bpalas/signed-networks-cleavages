# The Geometry and Memory of Social Cleavages in Signed Networks

**Pregunta central.** ¿Bajo qué condiciones los conflictos de distintas capas de una red signada constituyen un mismo clivaje que persiste entre temas y períodos?

**Pregunta predictiva.** ¿Esa división anticipa coincidencias futuras en dos asuntos excluidos del entrenamiento? El pronóstico se evalúa por separado.

El artículo se organiza en tres contribuciones. Primero se define la partición y su alcance. Luego se estudia la geometría de las capas y cuándo se pueden identificar los bandos. Por último se contrasta qué persiste y qué se puede pronosticar. Ver la [guía de trabajo](../CLAUDE.md) y el [estudio 15A](studies/cleavage/README.md).

**Destino de trabajo.** COMPLEX NETWORKS 2026 / PLOS Complex Systems. El 19 de marzo de 2027 es el objetivo interno heredado del proyecto. La convocatoria, elegibilidad y fecha oficial aún requieren verificación.

[Tres prioridades](paper/priorities.md) · [Plan de pruebas](paper/claims.md) · [Piloto 11](studies/scotus/README.md) · [Piloto 12](studies/un/README.md) · [Estructura del repositorio](paper/repository.md) · [Revisión de PR](paper/integration.md)

## Dos artículos, un contrato de observación

1. **Artículo principal.** Identificar la estructura de una división y evaluar su transferencia temporal y temática. Empezar donde el asunto viene etiquetado. La Corte Suprema de EE. UU. permite enumerar los bandos. DerStandard ofrece valoraciones directas de comentarios y exige controlar actividad y dirección. El Senado permite estudiar recambio y anclaje partidario. La ONU y el Parlamento Europeo permiten examinar límites de identificación. El Senado de EE. UU. tiene [un tema por votación](research/senate-topics.md). Los años 1945–1988 están abiertos para desarrollar la prueba. En 1989–2016 se reserva la transferencia entre temas. El DF4 ya empleó redes agregadas hasta el congreso 110. No equiparar automáticamente la pertenencia a una mayoría judicial con una opinión política.
2. **Artículo de datos.** [Inferir temas desde el texto](paper/text-and-data.md), propagar sus errores y estudiar Chile. La evaluación humana y las licencias condicionan la publicación del corpus. Este trabajo puede avanzar en paralelo.

Cada fuente necesita una unidad indivisible (caso, artículo, resolución, procedimiento), actor, período, tema versionado, signo observado y máscara de participación. Una red bipartita conserva las respuestas originales hasta **después** de dividir las unidades. Una relación directa con signo conserva su artículo de procedencia. Las ausencias no son votos neutrales. Evitar cortar un texto, decisión consolidada o procedimiento en varias muestras.

## Definición y límites

La [propuesta del estudio 14](paper/definition.md) distingue intensidad y semejanza entre capas. El [criterio estricto de 15A](paper/mathematical-properties.md) exige además el mismo óptimo y cohesión en ambos bandos en toda la cuadrícula. Los [estudios 15B a 16](studies/turnover/README.md) aportan calibración parcial y evidencia exploratoria. La versión con núcleo persistente y recambio sigue pendiente. La [auditoría de giros](paper/priorities.md) muestra cuándo un pronóstico acertado puede coincidir con un recambio de integrantes.

La [definición estructural](research/cleavage.md) exige antagonismo, transversalidad y persistencia de una misma división sobre una población y un intervalo declarados. Si coincide con grupos externos fechados, aporta evidencia de anclaje. Atribuir una identidad compartida, organización social o valores requiere medición externa. Un pronóstico acertado por sí solo no establece un clivaje. El [DF4 histórico](df4.md) conserva sus cuatro cláusulas y sus controles originales.

| Pregunta | Estimación | Cómo podría fallar |
|---|---|---|
| ¿Hay antagonismo? | Acuerdos dentro y desacuerdos entre bandos, tamaños, abstenciones, cobertura por signo. | La búsqueda repetida en el nulo reproduce la separación. |
| ¿Cuántos ejes? | Dimensión efectiva, concentración, brecha espectral y reproducibilidad al dividir artículos. | Una capa dominante, baja cobertura o ruido explican la concentración. |
| ¿Qué persiste? | Semejanza entre posiciones del panel común y continuidad individual medida por separado. | La deriva es compatible con error de estimación o con cambios de mezcla entre ejes fijos. |
| ¿Qué anticipamos? | Un único pronóstico congelado de coincidencia por pareja en dos temas futuros. | Solo transfiere uno, la referencia individual empata, o falta soporte para decidir. |

**Controles diferentes.** En Cl1 del DF4 se permutan signos y se repite la búsqueda PCD. SCM-FT añade restricciones de grado y requiere comprobar movilidad. En respuestas bipartitas se pueden fijar además los márgenes por actor y objeto y la máscara de participación. El nulo condicional en evaluación usa resultados futuros solo para la inferencia. Un rival predictivo se ajusta únicamente con el pasado. Ninguno sustituye al otro.

## Geometría, memoria y prueba externa

Sea $u_{kt}$ un eje centrado y unitario por tema sobre los mismos actores ordenados. El signo global es arbitrario. Con igual peso por capa,

$$
Q_t=L^{-1}\sum_k u_{kt}u_{kt}^\top,\quad
a_t=\lambda_1(Q_t),\quad d_t=1/\operatorname{tr}(Q_t^2).
$$

La traza es uno. $d_t$ va de 1 a $\min(L,n-1)$ y mide diversidad **entre** capas. Si el eje principal $v_t$ está identificado, la memoria histórica es $M_t=(v_{t-1}^\top v_t)^2$. Reportar también la brecha entre los dos primeros autovalores. Si hay empate, no asignar un eje único. Si la brecha es pequeña, comprobar estabilidad y considerar subespacios. La [implementación](../python/signed_roles/geometry.py) y las [pruebas](../tests/test_cleavage_pilot.py) tratan el empate numérico y la inversión de signos.

**Interpretación verificable.** La diversidad se puede recuperar comparando capas por pares. Al desarrollar la traza del cuadrado,

$$
d_t^{-1}=\frac{1}{L}+\frac{L-1}{L}\,\overline{(u_{kt}^{\top}u_{jt})^2}_{k\ne j}.
$$

Para $L\ge 2$, el promedio abarca parejas de capas distintas y no depende del signo elegido para cada eje. Si una capa se duplica muchas veces, su dirección gana peso. Por eso hacen falta unidades únicas y una sensibilidad a la taxonomía. Bajo direcciones independientes e isotrópicas en el subespacio centrado, la media teórica del término entre capas es $1/(n-1)$ por simetría y norma unitaria. Este valor sirve de referencia algebraica. La inferencia empírica debe respetar participación y márgenes.

**Qué sabemos al pronosticar.** Se retiran los temas de prueba de todos los años de entrenamiento, del filtro de actores y de la calibración. También se excluyen todas las observaciones posteriores al origen. El signo del producto de dos posiciones de origen anticipa coincidencia o discrepancia. No predice el sentido absoluto del voto ni qué asunto aparecerá. La memoria histórica y la concentración son candidatas para explicar la fiabilidad del pronóstico. El producto $a_t M_t$ es una hipótesis exploratoria.

**Un límite a la predicción.** Considérense las particiones centradas $a=(1,1,-1,-1)/2$ y $b=(1,-1,1,-1)/2$. Si todas las capas históricas siguen $a$, concentración y memoria valen uno. Con dos asuntos futuros que siguen $a$ el acierto balanceado vale 1. Si ambos siguen $b$ vale 0,25, aun con idénticos tamaños de grupo y polarización por asunto. Por tanto una garantía de transferencia exige alguna hipótesis que vincule destinos con historia, por ejemplo que se mantenga la distribución de direcciones. El piloto confronta esa posibilidad en una fuente concreta.

**Qué sabemos después.** Sea $Q_*$ el operador construido solo para describir los temas futuros ya revelados. La transferencia geométrica es $R=v_t^\top Q_* v_t$. Para un eje futuro identificado $w_1$, sea $m_*=(v_t^\top w_1)^2$. Por descomposición espectral,

$$
\lambda_1(Q_*)m_* \le R \le \lambda_1(Q_*)m_*+\lambda_2(Q_*)(1-m_*).
$$

Los pesos de las direcciones restantes suman $1-m_*$. Esta cota explica una observación retrospectiva. Ni $Q_*$ ni $m_*$ entran en el ajuste. $R$ tampoco es el acierto balanceado por caso. Con un pasado idéntico, un tema futuro puede ser paralelo u ortogonal al eje aprendido. Ver [contraejemplo](research/cross-domain.md) y [límites de los triángulos](research/structural-memory/README.md).

## Decisión de avance

El [registro de afirmaciones](paper/claims.md) indica qué está demostrado, qué es exploratorio y qué se abandonaría. El [protocolo del piloto](paper/pilot.md) fija la combinación aplicada a datos ya conocidos. Ninguna reserva nueva debe usarse para escoger el modelo. La comparación de frecuencias y la transferencia condicionada se informan incluso cuando contradicen nuestra interpretación.

[Especificación anterior íntegra](https://github.com/bpalas/signed-networks-cleavages/blob/e39a5d8150c450bd9bc58b5f4691e5ea19182e44/docs/spec.md) · [Preguntas y criterios históricos](research/questions.md) · [Alcance estricto](research/predictive-memory.md)

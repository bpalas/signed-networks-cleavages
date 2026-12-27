# ¿Cuándo una división política constituye un clivaje?

**Papel en el paper.** Esta nota contiene la definición. La pregunta central está en la [spec](../spec.md#1-pregunta-principal): ¿Cuando cambia la polarización, cambia también la estructura del conflicto? La definición dice cuándo una división se puede llamar clivaje. Donde falte evidencia se escribe *división persistente*.

La definición viene de la tesis y de C1 y C2. Exige identificar **qué división** existe, a quiénes abarca, qué temas ordena y durante cuánto tiempo se sostiene. Esto permite comparar dos redes aun si sus índices de polarización coinciden. Se formuló después de los pilotos y del experimento 09. Las pruebas de alcance mantienen sus criterios y sus resultados.

## Por qué hace falta observar la identidad de los actores

![Tres historias con igual polarización por capa](cleavage-example.svg)

**Proposición.** Ninguna colección de índices calculados por separado en cada red de tema y fecha, invariantes a renombrar actores dentro de esa red, determina en general si persiste una misma división entre temas y fechas.

**Prueba por construcción.** Sean cuatro actores y dos particiones $a=({+},{+},{-},{-})$ y $b=({+},{-},{+},{-})$. Para cada una, la relación entre dos actores distintos es el producto de sus signos. Ambas redes tienen dos vínculos positivos, cuatro negativos, bandos de igual tamaño y frustración nula. Una permutación intercambia las identidades de B y C y lleva una red a la otra. Por tanto cualquier índice con la invariancia indicada da el mismo resultado en todas las celdas del dibujo. Sin embargo, la identidad de la división puede permanecer fija, variar solo entre temas o cambiar simultáneamente en el tiempo. Al transferir $a$ a $b$ se aciertan cero de los dos acuerdos y dos de los cuatro conflictos. El acierto balanceado es 25 %. Transferir $a$ a sí misma da 100 %. Esto prueba la insuficiencia de los resúmenes por capa, sin afirmar que todo índice escalar sea incapaz de incorporar identidades.

En los conflictos cruzados cada tema puede tener su propia división persistente. Lo que falta es una división **común al conjunto declarado**. En la tercera fila cada fecha tiene una división común, pero su composición cambia. Dos fechas ilustran la diferencia lógica. En redes reales se necesitan ventanas antes y después para distinguir un cambio sostenido de una fluctuación. [Código de la figura](../../scripts/cleavage_example.py) y [prueba exacta](../../tests/test_cleavage_example.py).

## Definición operativa, con alcance explícito

**Un clivaje estructural es una división antagónica de actores reconocible en varios asuntos y sostenida durante un intervalo declarado.** La llamamos *anclada* si también se vincula a grupos externos observados independientemente. En prensa, el objeto es la estructura de conflictos reportados entre los actores estudiados. Extender la interpretación a identidades sociales, valores o bases de clase requiere mediciones externas.

La unidad es una trayectoria de particiones parciales $[z_t]=\{z_t,-z_t\}$, con $z_{it}\in\{-1,0,1\}$. El cero indica que el método se abstiene. Nunca se convierte en un bando adicional ni se interpreta como moderación sin evidencia externa. Se informan ambos tamaños de bando, la masa sin clasificar y los denominadores por signo. La unidad relacional $H_{ij,t}=z_{it}z_{jt}$ es invariante a cambiar el nombre de los dos bandos.

**La misma trayectoria debe sostener las tres propiedades.** No vale elegir una partición para maximizar el antagonismo, otra para ordenar cada tema y una tercera para maximizar la estabilidad. Se fija de antemano el estimador, los temas de evaluación, la población y las ventanas. Las réplicas del procedimiento completo deben conservar esa conexión.

| Propiedad | Qué observar | Qué podría refutar la interpretación |
|---|---|---|
| Antagonismo, Cl1 | Enlaces positivos relativamente más frecuentes dentro y negativos entre bandos frente a un nulo que repite la búsqueda. Informar ambos signos. | La actividad o los márgenes individuales reproducen la separación. |
| Alineación, Cl2 | Un mismo eje estimado sin los temas de prueba recupera los signos de al menos dos asuntos reservados. | Cada asunto es recuperable por separado y falla la transferencia conjunta con potencia suficiente. |
| Persistencia, Cl3 | Los bandos se reconocen en el panel común por encima del azar y del error de medición. Verificar también qué anticipa el eje anterior sobre los mismos asuntos. | El eje contemporáneo se reproduce dentro de cada fecha pero cambia de composición entre fechas más allá del ruido. |
| Anclaje, Cl4 | La partición concuerda con grupos externos fechados en mayor medida que bajo una reasignación comparable. | El predominio de un solo grupo o la cobertura selectiva explica la coincidencia. |

El criterio histórico, sus nulos y niveles siguen en [DF4](../df4.md). Esta propuesta hace más exigente la **identidad de la división** entre pruebas. Separa evidencia de existencia, alcance y competencia predictiva. Si se eligen temas por su buen resultado tras explorar muchos, hace falta otra muestra o una corrección por selección. Si dos agendas dividen de forma distinta, se describe el alcance de cada eje antes de hablar de una estructura general.

### Cómo contrastarlo sin sumar cláusulas en un número

Para dos actores clasificados, calcúlese el acierto balanceado $B_{s\to t,k}$ al aplicar los bandos de $s$ al tema reservado $k$ de $t$. Sea $N_{s\to t,k}$ la esperanza del mismo estadístico bajo el control especificado. La transferencia contemporánea usa $s=t$. La temporal usa un origen anterior. En ambos casos se informan todas las diferencias $B-N$ y su mínimo sobre los temas anunciados. Si hay pruebas válidas por tema, la conjunción usa el máximo de sus valores p. El tema con señal más fuerte no puede compensar a uno sin respaldo. La regla presupone una familia fijada antes de la evaluación.

Para el panel común clasificado de tamaño $n$, la concordancia entre dos fechas es

$$
a_{st}=\frac12\left(1+\frac{|z_s^\top z_t|}{n}\right).
$$

Se compara con reasignaciones que conservan los tamaños de bando y con la reproducibilidad al dividir artículos dentro de cada fecha. Un 85 % puede ser notable con bandos equilibrados o trivial si casi todos están del mismo lado. Examinar también cambios al retirar actores influyentes, igualar volumen, cambiar de detector o modificar la abstención. La [identidad del corte](cleavage-memory.md) muestra por qué mover a pocos actores muy activos puede cambiar muchas predicciones.

**Regla de lectura.** Con las tres primeras propiedades respaldadas en el mismo alcance, hablamos de clivaje estructural. Con Cl4 añadimos anclaje. Con antagonismo y alineación en una sola fecha, hablamos de una división compartida en esa fecha. Evidencia faltante, un único signo, un control inmóvil o poca potencia dejan indeterminada la condición correspondiente. Una prueba con suficiente potencia que contradiga una propiedad limita el alcance. Para sostener ausencia de efectos relevantes conviene fijar un margen de equivalencia. Los umbrales de [B2](https://github.com/bpalas/signed-networks-cleavages/pull/37) son propuestas de diseño.

## Qué muestran los datos y qué queda abierto

- **Chile v5.** En el [piloto de titulares](chile-v5.md) un eje por bloque anticipa pensiones y seguridad en los tres cuatrienios. La concordancia entre ventanas es 83,49 % y 82,97 % entre 315 y 370 actores, respectivamente. Son indicios de alineación y continuidad. Falta validar temas, actores, signos, estabilidad de la medición y las cláusulas sobre una misma trayectoria. La tesis y v5 pueden compartir fuentes y no constituyen réplicas independientes.
- **DerStandard.** Los bandos de 2019 predicen coincidencias posteriores en ambos temas políticos. El informe paralelo sitúa un aumento del acierto en septiembre de 2015 y lo describe también entre las mismas personas. El alza general ya tiene antecedentes. [Qué queda por contrastar](derstandard-memory.md). Una nueva hipótesis exige datos independientes.
- **Alcance adicional.** Excluir historia de pareja, vecinos comunes y condicionar en afiliación evalúa el valor añadido del eje en una subpoblación. En el [contraste estricto](predictive-memory.md) de Chile esa intersección quedó vacía con la cobertura de la Cámara. El fracaso de una regla de superioridad no implica ausencia de clivaje. Si la coalición reproduce exactamente los bandos, el anclaje puede ser perfecto y la información incremental nula.

## Próxima prueba decisiva

En datos independientes, usar la misma estimación y las mismas reglas de cobertura para distinguir tres situaciones con antagonismo comparable. Primero, una división que se intensifica sin cambiar quién integra los bandos. Segundo, temas antes cruzados que comienzan a enfrentar a los mismos actores. Tercero, una división común que cambia de composición. Separar actividad y recambio con paneles comparables. Verificar los tres casos con señales conocidas y con controles de volumen antes de atribuir un cambio a un acontecimiento histórico. Una caída del acierto de un eje fijo, por sí sola, no permite distinguirlos.

**Estado al 26 de diciembre de 2026.** La matriz de la [spec](../spec.md#1-pregunta-principal) separa la primera situación, que es una activación, de la tercera, que es un realineamiento. El experimento 10 la ensaya con datos ya abiertos y va en la rama `research/01c-derstandard`. Falta confirmarla en la Cámara de Representantes de EE. UU., sin abrir. La segunda situación es la transversalidad. Hasta ahora solo se ha visto en un foro.

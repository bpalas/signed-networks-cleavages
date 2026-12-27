# Preguntas de investigación y criterios de evidencia

> **[¿Cuando cambia la polarización, cambia también la estructura del conflicto?](../spec.md#1-pregunta-principal)**
>
> El paper sigue tres dimensiones por separado: intensidad, identidad de los bandos (C2) y transversalidad (C1).

Las dos preguntas de fondo no cambian. ¿Bajo qué condiciones los conflictos de
distintas capas de una red se organizan alrededor de un mismo eje de división,
y cómo emerge, persiste o desaparece ese eje en el tiempo? La
[definición de clivaje](cleavage.md) dice qué exige cada palabra.

Una capa representa un tipo de relación o un tema. Un período es una ventana
de observación. Seguimos a los mismos actores cuando hay cobertura suficiente.
La unidad de comparación es la red en un período para C1 y la trayectoria
de esa red para C2. Los casos y los algoritmos pueden cambiar sin cambiar
estas dos preguntas.

## C · Preguntas centrales sobre el fenómeno

### C1 · ¿Cuándo dividen los distintos temas a los mismos actores en los mismos bandos?

Una explicación es que existe un eje compartido que organiza antagonismos en
varios temas. Otra es que cada tema sostiene una división propia y la semejanza
agregada proviene de una capa dominante, de la actividad o de la cobertura.

**Evidencia a favor.** Detectar antagonismo dentro de los temas y recuperar
relaciones de varios temas reservados usando solo los demás. Comparar el
acierto balanceado con modelos nulos que mantengan las oportunidades de
observación y con la historia del propio tema. Mostrar el resultado por tema
y al retirar cada capa. Una sola transferencia exitosa dice poco sobre el conjunto.

**Qué cambiaría la interpretación.** Si los temas son predecibles por separado
pero la transferencia entre ellos falla con potencia suficiente, favorecemos
conflictos cruzados. Si también falla la recuperación individual, queda abierta
la posibilidad de información insuficiente.

### C2 · ¿Cómo emerge, persiste, se reorganiza o desaparece un eje común?

Seguimos por separado la transferencia entre temas y la continuidad de los
bandos. Un cambio de agenda puede alterar la primera aunque las posiciones
de los actores permanezcan estables.

| Trayectoria posible | Qué buscar en datos reservados | Explicación alternativa que controlar |
|---|---|---|
| Emergencia | La transferencia antes débil se extiende a varios temas y se sostiene en ventanas posteriores | Aumento del número de observaciones |
| Persistencia | Los bandos del pasado predicen temas y períodos posteriores | Repetición de las mismas parejas |
| Realineamiento | Hay transferencia entre temas actuales pero falla la predicción desde el pasado y cambian posiciones en el panel común | Recambio de actores |
| Disolución | Se pierde transferencia entre temas que conservan antagonismo y señal individual | Pérdida de cobertura o deterioro de la medición |

**En la matriz del paper estas palabras son más estrechas.** Persistencia:
siguen los bandos y la intensidad. Realineamiento: cambian los bandos y la
intensidad sigue igual. Si solo cambia la intensidad, es activación o
debilitamiento. Si cambian las dos, es transformación conjunta. La matriz no
exige transferencia entre temas. Emergencia y disolución son cambios de
transversalidad.

Comparar períodos de cobertura semejante y estimar la incertidumbre por bloques.
Dos ventanas permiten describir un contraste. Para hablar de trayectoria hace
falta observar qué ocurre antes y después de la transición. La generalidad se
evalúa repitiendo C1 y C2 con el mismo protocolo en otras redes.

**Vocabulario.** Siguiendo [DF4](../df4.md), la combinación de antagonismo y
alineación identifica un candidato a eje compartido. La persistencia aporta
la tercera condición de clivaje. El anclaje externo se contrasta por separado
cuando hay grupos observables. Una dimensión baja por sí sola es descriptiva.

## M · Preguntas metodológicas al servicio de C1 y C2

| ID | Pregunta | Qué decisión habilita | Estado |
|---|---|---|---|
| M1 → C1 | ¿Cuándo se puede recuperar una división con el ruido y la cobertura disponibles? | Decidir cuándo declarar un caso indeterminado | [Potencia](power.md) y [simulación pareada](recovery.md). Falta calibración por fuente |
| M2 → C1, C2 | ¿Cuándo el acoplamiento recupera estructura y cuándo induce consenso? | Elegir estimador y pesos solo en entrenamiento | [Control con dos pesos](supra-controls.md). Falta validar predicción en datos reservados |
| M3 → C2 | ¿Cómo distinguir rotación de bandos, cambio de temas y cambio de composición? | Fijar panel y contrastes temporales | [Dimensión y rotación](dimensionality.md) y [nulo temporal](temporal-null.md) |
| M4 → C1, C2 | ¿Cuánto depende la convergencia de una capa? | Medir la sensibilidad de la dirección del cambio | [Omisiones y simulaciones](robustness.md). Falta calibrar el mínimo con participación real |

El estimador se evalúa contra bandos conocidos en simulación y predicciones
en datos reservados en las aplicaciones. La semejanza que el acoplamiento
favorece matemáticamente no sirve por sí sola como validación independiente.

## E · Preguntas exploratorias nacidas de los resultados

| ID | Observación que originó la pregunta | Pregunta nueva | Prueba independiente propuesta |
|---|---|---|---|
| E1 → C1, C2 | [ONU](vote-replication.md). Al quitar el conflicto palestino se invierte la tendencia | ¿Un tema antes cruzado se acercó al resto? | Reservar resoluciones de otros años y predecirlas desde los otros cinco temas |
| E2 → C2 | [Corte Suprema](vote-influence.csv). Las seis omisiones conservan la dirección del cambio | ¿La convergencia se distribuye entre temas? | Repetir en otra composición estable y calibrar M4 con el tamaño real de cada capa |
| E3 → M1 | [Simulación](recovery.md). Más señal media por arista puede coexistir con peor recuperación | ¿Cuánto influyen ejes competidores y dependencias entre pares? | Variar tamaño y grado alrededor del cruce de señal con semillas nuevas |
| E4 → M2 | [Control sin señal](supra-controls.md). El ajuste conjunto genera ejes casi idénticos | ¿Cómo seleccionar pesos que eviten consenso artificial y retengan señal débil? | Comparar pesos elegidos por transferencia y por ajuste interno sobre paneles independientes |
| E5 → C1 | [ONU 1995–1999](un-transfer.md). En 102 de 132 votaciones hay menos de cinco países en la minoría | ¿Predicen los otros temas una minoría recurrente o dos coaliciones amplias? | Repetir en otra ventana por tamaño de minoría con márgenes de voto fijos |
| E6 → M3, C2 | [ONU con panel fijo](persistence.md). Alta similitud de posiciones y baja continuidad de signos | ¿Cuándo una frontera de clasificación genera rotación aparente? | Comparar cortes y abstención en ventanas reservadas, con cobertura explícita |
| E7 → M3 | [Industrias FF49](persistence.md). Un eje residual reproducible dentro de la ventana cambia respecto de la anterior | ¿Cambian los sectores o se intercambia el orden de dos modos? | Comparar proyectores de rango dos, brechas y sensibilidad a fechas y factores |
| E8 → C1 | [Política y cine](cross-domain.md). La ventaja frente a frecuencias es grande en la Corte y débil o negativa en las otras fuentes | ¿Cuándo importa conocer las coaliciones además de la propensión individual? | Medir en entrenamiento si se alterna el bando favorable y contrastar la ganancia en categorías y fechas reservadas |

Los contrastes temporales de ONU y Corte no establecieron un cambio significativo.
E1 y E2 siguen abiertas. Para convertir una exploración en hipótesis de contraste,
registrar antes de mirar la nueva muestra la predicción, el resultado que la
debilitaría, el conjunto reservado, el nulo y la corrección por comparaciones.
Mantener el vínculo con el hallazgo de origen.

## Resultado de E5 y alcance para C2

El [contraste con márgenes fijos](margins.md) distingue transferencia repetida
y continuidad de los actores en cada bando. La primera puede subsistir cuando
la segunda es débil. Evaluar ambas por separado y conservar el control por
tamaño de minoría. La [auditoría de C2](persistence.md) matiza la primera
lectura de la ONU. Los cambios en las etiquetas binarias coexisten con
posiciones continuas y rangos similares en un panel fijo. No se modifica la definición DF4 a partir de estos pilotos.

## Protocolo del artículo y primera evaluación

La [primera evaluación de C1](un-transfer.md) cubre 1995–1999. Para replicar **C1**
en votos de la ONU, separar resoluciones completas de tema único
antes de proyectarlas a pares. En ventanas anteriores elegir los pesos por
transferencia dejando un tema fuera. Congelarlos antes de evaluar una ventana
posterior reservada. Comparar con ejes independientes, agregación simple e historia
propia, reportando cobertura y el desempeño de cada signo. Para C2 repetir con
cortes cronológicos sucesivos y distinguir pares recurrentes de nuevos.
La muestra de 2000–2019 ya sirvió para explorar E1. Documentar qué ventanas
son realmente nuevas antes de describir una evaluación como confirmatoria.

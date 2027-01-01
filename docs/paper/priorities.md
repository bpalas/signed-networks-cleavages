# Tres contribuciones y una decisión antes de abrir reservas

**Pregunta del artículo.** Cuando dos conflictos tienen la misma intensidad, ¿cómo sabemos si enfrentan a los mismos bandos en distintos temas y períodos?

La prioridad es **identificar qué división se conserva**. El pronóstico aporta una prueba externa cuando hay soporte. Conviene estudiar la relación entre fuerza y semejanza incluso si la predicción no mejora.

| Orden | Contribución | Avance comprobado | Qué falta para sostenerla |
|---|---|---|---|
| 1 | Definir el clivaje estructural | Del [ejemplo de cuatro actores](../research/cleavage.md) al [criterio estricto de 15A](mathematical-properties.md). El [control sintético](../studies/cleavage/README.md) estima los bandos y comprueba cohesión y oposición en casos separados de dos temas y dos períodos. | Replicar el ensayo de la Corte y distinguir identidad exacta de continuidad con recambio. El anclaje social requiere otra medición. |
| 2 | Caracterizar la geometría y la identificación | [Fuerza y semejanza](../studies/definition/README.md), [dimensión efectiva](../spec.md). [Unicidad de la tabla](../studies/un/README.md), [potencia por par](../studies/identification/README.md) y [auditoría de giros](../studies/calibration/turn-audit.csv). Hay controles con respuesta conocida. | Calibrar la decisión completa con solapamientos intermedios, dos ejes persistentes, cambios de composición y decisiones encadenadas. |
| 3 | Medir memoria y alcance predictivo | [Corte](../studies/scotus/README.md) y [ONU](../studies/un/README.md) con doble exclusión. Los controles de tasas y el nulo responden a preguntas distintas. | Réplica independiente con potencia suficiente. Los datos actuales no justifican afirmar que la memoria mejora la predicción de la ventaja. |

## Qué explican las dos calibraciones

Una predicción de coincidencias puede resultar útil incluso cuando cambia la identidad de los bandos. El nulo que mantiene márgenes pregunta si la predicción encaja con los votos más de lo esperable bajo ese control. No comprueba si la historia y el futuro tienen exactamente los mismos integrantes.

- La [calibración libre](calibration.md) permite coincidencias accidentales al sortear los bandos. Genera votos Bernoulli con participación fija y márgenes variables. Con una señal fuerte, la versión original declaró al menos un par en 26 de 100 simulaciones judiciales de giro.
- El [estudio 13](identification.md) fija los márgenes de cada tabla y fuerza giros casi ortogonales, con coseno centrado al cuadrado de hasta 0,05. Registró 0 de 100 familias en ese escenario a fuerza 4. También cambia la elección del panel. Los parámetros de fuerza de ambos generadores tienen escalas distintas.
- **Comprobación posterior.** Reutilizamos las 100 semillas de la primera simulación con los mismos votos en cada comparación. Corregimos el recorrido del nulo y eliminamos el filtro de simulaciones. La regla pasó en 25 de 100 familias y 151 de 3.000 pares. Cada familia contiene dos orígenes de 15 pares. El parámetro de similitud describe los bandos simulados y solo se usa después para interpretar el resultado.

| Semejanza de los bandos plantados | Orígenes | Con algún par declarado, original | Con algún par declarado, corregido |
|---|---:|---:|---:|
| Hasta 0,05 | 89 | 0 | 0 |
| Más de 0,05 y hasta 0,25 | 68 | 0 | 0 |
| Más de 0,25 | 43 | 27 | 25 |

En las 21 familias en que **ambos** giros cumplen el límite 0,05 no hubo declaraciones. Esta separación es compatible con la diferencia entre estudios. No estima el efecto causal de cada cambio de diseño. El corte 0,25 se examinó después de observar los resultados. No se propone como umbral para clasificar clivajes.

**Qué mide el 98 %.** En el estudio 13, con una división estable de fuerza 4, se recupera el 97,7 % de los pares verdaderos en la Corte, el 0 % en la ONU y el 36,5 % en Europa. Es potencia media por par bajo esa simulación. En Europa, el escenario mixto produce al menos una declaración incorrecta en el 30 % de las familias. En la ONU el generador no reproduce el exceso observado y solo el 13,3 % de los pares tiene movilidad en ambos temas. La calibración libre también falló al reproducir el exceso de la ONU. La potencia de detectar *algún* par y la de detectar *cada* par tienen denominadores diferentes.

## Estudio 15 · Desde la definición hasta la validación

**15A · Control sintético realizado.** La [implementación](../../python/signed_roles/cleavage.py) comprueba una partición fija sobre un panel completo de 4 a 16 actores. El margen identifica la condición más débil y admite el veredicto «indeterminado». La [distribución exacta](../studies/cleavage/single-layer-null.csv) corresponde a una sola capa.

**15B, 15C y 16 · Desarrollo realizado.** Ver [resultados y limitaciones](../studies/turnover/README.md). La prioridad es estimar el ruido dentro de cada capa antes de fijar una tolerancia al recambio. Los puntos siguientes conservan el diseño de desarrollo, con controles de selección y validación independiente aún pendientes.

1. Fijar antes del ajuste una cuadrícula mínima de dos asuntos por dos períodos. Separar unidades completas y expedientes relacionados. Reservar una parte de cada capa para comprobar signos y mantener fuera del ajuste cualquier voto usado para validación.
2. Comparar la partición estricta con un núcleo común definido en el entrenamiento y medir la cobertura perdida al permitir abstenciones. En cada capa exigir evidencia separada de exceso de acuerdo dentro de los bandos y exceso de desacuerdo entre ellos, frente al nulo adecuado. Informar abstenciones, tamaños, signos, soporte y variación del estadístico. Repetir la selección dentro de cada simulación si se busca el mejor alcance.
3. Comparar fuerza y semejanza con los mismos actores y pesos definidos de antemano. Exigir transversalidad en los dos períodos y persistencia en los dos temas. Calibrar conjuntamente el criterio de semejanza y el antagonismo. Para varios alcances candidatos controlar la probabilidad de declarar alguno por error. La falta de soporte conserva su lugar en la familia.
4. Con las máscaras ya abiertas de Corte y ONU, comparar giro libre, casi ortogonal, solapamiento intermedio y sustitución parcial de personas. Incluir mezcla de dos ejes, tres bandos y decisiones repetidas. Medir por separado error por familia, potencia por alcance verdadero, cobertura e incertidumbre Monte Carlo. Recalibrar el estimador de varias tablas con el nuevo muestreo antes de usarlo para decidir.
5. Si se controlan los errores y la potencia alcanza el objetivo en los mecanismos relevantes, fijar fuente, cortes, versión del código, efecto mínimo y regla de apertura. Si falla, publicar el límite observado y estudiar el clivaje como estructura descriptiva.

## Función de cada fuente

- **Corte Suprema de EE. UU.** Desarrollo con 1995–2014. Proteger los años anteriores hasta comprobar exposición previa, cambios de composición y protocolo.
- **Senado de EE. UU.** [2.513 proyectos en 1945–1988](../research/senate-topics.md) permiten preparar una prueba por proyecto y congresos completos. La transferencia no se ha calculado. Los congresos 101–110 tuvieron análisis agregados previos. Proteger la transferencia temática de 101–114.
- **ONU y Parlamento Europeo.** Controles de soporte e identificación. La participación y los márgenes europeos ya se usaron en simulación. No se midió aquí la transferencia real europea.
- **DerStandard.** Caso principal de interacciones con signo directo. [Alineación e intensidad](../research/derstandard-align.md) pueden variar por separado. Adaptar el criterio a la dirección de los votos, a usuarios sin interacción y a redes grandes. El análisis actual es exploratorio.
- **Birdwatch.** Contraste complementario de dimensión. [Un segundo eje](../research/birdwatch-axes.md) no mejoró el acierto por parejas en el ensayo exploratorio de 2021.
- **Chile.** [Las diez diferencias con coaliciones](../research/chile-coalitions.md) incluyen cero en sus intervalos. No acreditan equivalencia. La validación temática y los métodos de estabilidad pertenecen al [artículo de datos](text-and-data.md).

[Registro de afirmaciones](claims.md) · [Revisión de integraciones](integration.md)

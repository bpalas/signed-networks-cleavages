# Estudio 15A · Protocolo de comprobación sintética

**Estado.** Reconstrucción reproducible de un prototipo ya explorado. Los ejemplos se conocían antes de escribir este protocolo. La afirmación empírica [G2](../../paper/claims.md) permanece abierta. El estudio no consume reservas ni estima un efecto poblacional.

## Qué se exige

Para un panel fijo de cuatro actores comprobar un solo candidato en toda la cuadrícula $(X,1),(Y,1),(X,2),(Y,2)$. La [nota matemática](../../paper/mathematical-properties.md) define el margen mínimo sobre los cortes y la cohesión de cada bando. La enumeración incluye como rival la asignación de un solo bando. La tolerancia descriptiva y el umbral sustantivo se fijan en cero en esta demostración. Se usa un resguardo numérico de $10^{-12}$.

1. **Ajuste.** Sean $a=(+,+,-,-)$ y $b=(+,-,+,-)$. Cuatro decisiones de ajuste siguen $a,a,-a,-a$. Con dos sí por decisión y participación completa, por simetría cada persona coincide con una de las otras tres bajo el nulo uniforme. Restar $1/3$ a la tasa de coincidencia de cada pareja. Fijar el óptimo único salvo signo, con un mínimo de dos integrantes por bando. Si falta ese candidato, el método se abstiene.
2. **Evaluación.** Cada capa usa seis decisiones distintas de las de ajuste. Calcular la diferencia entre la fracción de coincidencias y la media del nulo de esa capa. Usar tres veces cada orientación de $a$ para la capa estable y tres de cada orientación de $b$ para la capa cruzada. La capa sin señal usa las seis asignaciones posibles con dos sí una vez cada una. Las decisiones son distinguibles aunque coincidan sus votos.
3. **Alcance.** Evaluar las cinco historias de la [tabla de resultados](README.md). Una capa contraria basta para contradecir el candidato. La cuadrícula debe estar completa para evaluarlo. El diagnóstico de falta de soporte prevalece si faltan entradas. Una capa sin señal da margen cero en el ejemplo, por lo que no se declara identidad.
4. **Nulo de una capa.** Enumerar las $6^6$ secuencias con dos sí por decisión. Conservar las 1.860 en que cada actor emite tres sí. Todas pesan igual. Mantener fija la partición de ajuste, calcular el margen de cada tabla y contar las tablas con margen mayor o igual al observado. El [CSV](single-layer-null.csv) incluye los empates en la cola superior. El redondeo de presentación es a seis decimales.

La misma matriz se reutiliza en las celdas ideales que representan el mismo patrón. Las cuatro celdas no son cuatro réplicas independientes. La cola de una capa contrasta un nulo de márgenes fijos. No establece la identidad de una partición en la población, el anclaje en grupos externos ni la capacidad de predecir votos futuros.

## Controles

- Comparar el cálculo por cortes con la enumeración directa de la puntuación en las 64 redes completas firmadas de cuatro actores.
- Comprobar inversión de etiquetas, empates, abstención, ausencia de soporte, cambio de integrantes, falta de cohesión y la cota ante perturbaciones. En el contraejemplo de dieciséis actores la semejanza supera $0{,}5$ aunque cambien dos integrantes.
- Reproducir las dos tablas publicadas desde el [script](../../../scripts/studies/cleavage_validation.py). Ver [pruebas del estimador](../../../tests/test_cleavage.py) y [prueba de reproducción](../../../tests/test_cleavage_validation.py).

## Siguiente decisión · 15B

Proponemos calibrar la regla completa con patrones de participación ya explorados, ajustando el candidato de nuevo en cada réplica. Comparar ruido, estabilidad, cambios de intensidad, giro parcial o completo, dos ejes persistentes y decisiones encadenadas. Registrar error por familia, potencia, cobertura, abstenciones e incertidumbre por simulación. Comparar la definición estricta con la [semejanza del estudio 14](../../paper/definition.md) sobre el mismo panel.

En la Corte, derechos civiles y derecho penal en 1995–1999 y 2000–2004 forman un ejemplo de desarrollo elegido por cobertura ya observada. Separar expedientes consolidados antes de proyectar la red y mantener el ajuste fuera de las unidades de evaluación. Si se prueban varios alcances, repetir la selección en el nulo o usar otra muestra. Fijar los criterios de error y potencia antes de evaluar una reserva. El [plan](../../paper/priorities.md) conserva las demás fuentes y sus restricciones.

# Historial de integración y decisiones científicas

## Revisión del 29 de diciembre de 2026

La [prioridad del manuscrito](priorities.md) es comprobar una misma partición en varios asuntos y períodos. Conservar un estudio en el repositorio permite auditar sus resultados. Las condiciones de confirmación siguen en el [registro de afirmaciones](claims.md).

| PR | Decisión |
|---|---|
| 51, 52 y 53 | Integradas en la base de esta revisión. La apertura del 10 consume el sello, se corrigió el tratamiento de afiliaciones ausentes y se documentó el volumen de los sorteos del foro. |
| 35 | Cerrada al quedar desactualizada la organización en dos frentes. La [guía del repositorio](repository.md) distingue los dos artículos. |
| 36 y 37 | Cerradas tras recuperar los doce archivos nuevos mediante [63](https://github.com/bpalas/signed-networks-cleavages/pull/63). [Métodos para Chile](text-and-data.md) con validación humana y calibración aún pendientes. |
| 44 | Integrada mediante [64](https://github.com/bpalas/signed-networks-cleavages/pull/64). La carga opcional exige versión y derechos confirmados. Solo se ejecutaron pruebas sin conexión de esta herramienta. |
| [58](https://github.com/bpalas/signed-networks-cleavages/pull/58) | [Senado](../research/senate-topics.md) como fuente de desarrollo. Se filtran las dos tablas antes de la unión y se detectan cachés incompletas. |
| [59](https://github.com/bpalas/signed-networks-cleavages/pull/59) y [60](https://github.com/bpalas/signed-networks-cleavages/pull/60) | Conservar el método original con `--legacy` y las correcciones por separado. [Comparación de las dos calibraciones](priorities.md) y [límites del estimador](definition.md). |
| [61](https://github.com/bpalas/signed-networks-cleavages/pull/61) | [DerStandard](../research/derstandard-align.md) como alineación retrospectiva. El panel y la selección de secciones dependen de todo el período. |
| [62](https://github.com/bpalas/signed-networks-cleavages/pull/62) | [Birdwatch](../research/birdwatch-axes.md) como contraste de dimensión. Los resultados de potencia por parte no bastan para conocer la potencia conjunta en todas las condiciones. |

## Registro anterior a la integración de los pilotos 11 y 12

Las recomendaciones siguientes describen el estado previo. Los números de línea y las observaciones corresponden a las revisiones enlazadas en el inventario histórico.

Revisión de las 25 propuestas abiertas al partir de [e39a5d8](https://github.com/bpalas/signed-networks-cleavages/tree/e39a5d8150c450bd9bc58b5f4691e5ea19182e44). El [inventario](../research/structural-memory/branches.md) enlaza las revisiones exactas. Las PR 50 y 55 ya están en esa base. Esta página propone un orden de integración. Las ramas originales conservan sus resultados y su estado.

**Primero** integrar la [especificación](../spec.md), las [pruebas](claims.md) y el [piloto 11](../studies/scotus/README.md). Después rescatar la infraestructura mínima del foro y el informe de 2022, corregir el control de coaliciones y traer la calibración temporal. La réplica en la ONU puede comenzar con la base actual.

## Riesgos que afectan la interpretación

| Prioridad | PR | Condición de integración |
|---|---|---|
| Alta | [51](https://github.com/bpalas/signed-networks-cleavages/pull/51) · borrador | Separar la conversión a Parquet y sus dependencias, los experimentos terminados y el 01c en progreso. Mantener a la vista las 29 de 35 ventanas disponibles de 01c y la ausencia del informe final. Bloquear el uso confirmatorio del 10 hasta resolver la reapertura descrita abajo. |
| Alta | [52](https://github.com/bpalas/signed-networks-cleavages/pull/52) · primer informe a integrar | Traer tras el conversor de 51. Probar la generación desde los TSV con DuckDB. Declarar el volumen real tras tomar artículos completos, que puede sobrepasar los 50.000 votos previstos. Conservar los tres trimestres favorables, el quiebre de 1,5 puntos que no alcanza los 2 exigidos y la diferencia incierta en guerra. Marcar 2022 como examinado. |
| Alta | [53](https://github.com/bpalas/signed-networks-cleavages/pull/53) · anclaje | Corregir las etiquetas desconocidas, probarlas y regenerar las tablas. Documentar cómo reconstruir las entradas de acceso restringido. Mantener los diez intervalos que incluyen cero. Comparar redes y afiliaciones sobre las mismas observaciones con fecha válida. |
| Alta | [12](https://github.com/bpalas/signed-networks-cleavages/pull/12) → [43](https://github.com/bpalas/signed-networks-cleavages/pull/43) | Extraer la comparación de paneles y la calibración de eje estable a una rama nueva sobre la base actual. Comparar también a volumen igualado. Ambas arrastran la migración previa si se fusionan completas. |
| Media | [41](https://github.com/bpalas/signed-networks-cleavages/pull/41) · otra derivación de 12 | Conservar su simulación de cambios tras resolver las estadísticas ausentes y reconciliar la documentación con 43. |
| Media | [13](https://github.com/bpalas/signed-networks-cleavages/pull/13) → [14](https://github.com/bpalas/signed-networks-cleavages/pull/14) → [15](https://github.com/bpalas/signed-networks-cleavages/pull/15) | Separar de la cadena que llega por 12 si se necesita antes la comparación entre nulos. En 14, dividir el tiempo antes de proyectar y comparar márgenes bipartitos con márgenes proyectados. En 15, la referencia al pasado del propio tema sirve cuando ese pasado está disponible. Informarla aparte de la doble exclusión completa. |

### Cuatro pruebas que faltan

1. **Una apertura consume el sello.** En [divides_confirm.py, líneas 117–140](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/scripts/divides_confirm.py#L117-L140), un fallo después de `opened` y antes del CSV deja reutilizable el último sello. Simular la excepción en un directorio temporal y exigir que el segundo intento falle antes de descargar. Registrar el incidente y cualquier nuevo sello. En [divides.py](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/scripts/divides.py#L483-L491) igualar orígenes y cohortes a 2 y 8 años. En el informe 10 retirar la conversión de semejanza a porcentaje de personas que cambian de bando. El [análisis de memoria](../research/structural-memory/README.md) muestra el problema. En 08 reconciliar año con semestre por tema antes de interpretar la prueba.
2. **Un actor ausente debe producir abstención.** En [same_label](https://github.com/bpalas/signed-networks-cleavages/blob/21e259b62107c389690707322e9f387fcc58321a/scripts/chile_coalition_axis.py#L80-L84), `get_indexer` devuelve −1 para actor o semestre ausente. NumPy selecciona entonces la última fila o columna. Enmascarar antes de indexar y tratar también `NaN` como desconocido. Probar ambos extremos, período ausente y celda vacía. El defecto es potencial. Falta cuantificar qué filas reales afecta.
3. **Una simulación ausente no aporta evidencia.** En [c2_calibration.py](https://github.com/bpalas/signed-networks-cleavages/blob/13d3ec4ef929b894979a299a26fbf4376de64448/scripts/c2_calibration.py#L300-L314) las comparaciones con `NaN` dan falso. Un observado ausente puede recibir el p mínimo. Exigir observado finito, informar réplicas válidas y dejar el contraste indeterminado cuando falte soporte.
4. **El denominador debe ser auditable.** En [Cl2 de Rust](https://github.com/bpalas/signed-networks-cleavages/blob/84fa97ff04be7ffe9a04ff051a681ae1523071ad/rust/src/df4/mod.rs#L123-L173) el acierto divide por parejas clasificadas y se exporta el tamaño de destino. Probar destino sin solapamiento, parcialmente clasificable y completo. Exportar ambos recuentos, tratar explícitamente el cero y documentar las semillas por cláusula. La agrupación de fechas sirve como descripción transversal.

## Infraestructura, documentación y artículo de datos

| PR | Recomendación |
|---|---|
| [2](https://github.com/bpalas/signed-networks-cleavages/pull/2) → [42](https://github.com/bpalas/signed-networks-cleavages/pull/42) y [54](https://github.com/bpalas/signed-networks-cleavages/pull/54) | Sustituir las especificaciones competidoras por la actual tras revisión. Conservar niveles de evidencia y resultado adverso del 09. De 54 conservar la distinción entre intensidad e identidad, corrigiendo la interpretación de K y separando los nulos de Cl1 y SCM-FT. |
| [35](https://github.com/bpalas/signed-networks-cleavages/pull/35) | Actualizar la guía de trabajo para los dos artículos. A8 precede a B6 y B7 en Chile. Las fuentes con temas proporcionados pueden avanzar. |
| [36](https://github.com/bpalas/signed-networks-cleavages/pull/36) → [37](https://github.com/bpalas/signed-networks-cleavages/pull/37) | Recuperar estabilidad temática, potencia y resultados sin soporte en el [artículo de datos](text-and-data.md). Alinear la exigencia conjunta y la familia de correcciones con cada protocolo. |
| [45](https://github.com/bpalas/signed-networks-cleavages/pull/45) | Ya contenida en 51. Evitar una segunda incorporación de 01–05. |
| [44](https://github.com/bpalas/signed-networks-cleavages/pull/44) | Opcional para custodia privada. Fijar revisión, verificar huellas y permisos antes de cualquier transferencia. |
| [4](https://github.com/bpalas/signed-networks-cleavages/pull/4) | Actualizar el plan de migración si se adopta Rust. La réplica del piloto es independiente de esa decisión. |
| [5](https://github.com/bpalas/signed-networks-cleavages/pull/5) → [6](https://github.com/bpalas/signed-networks-cleavages/pull/6) → [7](https://github.com/bpalas/signed-networks-cleavages/pull/7) → [8](https://github.com/bpalas/signed-networks-cleavages/pull/8) → [9](https://github.com/bpalas/signed-networks-cleavages/pull/9) → [10](https://github.com/bpalas/signed-networks-cleavages/pull/10) | Mantener el orden de referencias, lectura, núcleos, ejecución, concordancia y estabilidad. Actualizar la base y repetir CI en cada paso. La ejecución de 6 estaba cancelada al revisar. Verificar paridad con Julia. |
| [11](https://github.com/bpalas/signed-networks-cleavages/pull/11) | Esperar a la prueba del denominador y a la validación de 5–10. Separar las dependientes científicas para poder evaluarlas ahora. |

## Qué se comprobó

- Se revisaron objetivos, dependencias, revisiones y estados de las 25 propuestas. La lectura detallada del código se concentró en las decisiones científicas anteriores.
- La simulación de fusión con `git merge-tree` sobre `e39a5d8` encontró conflictos de documentación en 2, 12–15, 36, 37, 41–43 y 45. Reconciliar `docs/research/status.md`, la hoja de ruta y la especificación según corresponda. Volver a comprobar tras cada cambio de base.
- En una copia aislada con 51, 52 y 53 juntas pasaron 338 pruebas de Python, con cinco avisos. Se usaron Julia, las dependencias de temas y del foro y la referencia local de la tesis. Esta comprobación de compatibilidad no cubre los cuatro casos anteriores ni reproduce los estudios desde las fuentes. No se abrió ninguna reserva.

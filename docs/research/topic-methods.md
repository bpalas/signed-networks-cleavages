# A1 · Cómo descubrir asuntos en extractos políticos en español

**Decisión para Chile v5.** Comparar primero dos tamaños de E5 multilingüe
con el mismo agrupamiento. Después comparar EOM y leaf con una alternativa
léxica que prescinda de embeddings. El objetivo es reconocer el mismo asunto
cuando cambian sus protagonistas. Una lista de nombres puede ser muy coherente
y fracasar en esa prueba.

La unidad es el extracto con contexto, deduplicado dentro del artículo según
[el constructor](../../python/signed_roles/builders/edge_topics.py). Se conserva
el vínculo a todas sus aristas. Ajustar con un extracto por artículo y mantener
juntos todos sus fragmentos al separar muestras. El [piloto](topic-pilot.md)
ya cruzó enmascaramiento, selección y tamaño mínimo. La siguiente comparación
debe aislar el efecto de cada decisión.

## Evidencia y decisiones

| Método y fuente consultada | Qué aprende y unidad | Riesgo en prensa chilena | Decisión para el piloto |
|---|---|---|---|
| [BERTopic, Grootendorst](https://github.com/MaartenGr/BERTopic/tree/9036123c97aaa9a6cc4bec4a6db1a7caf9209df6), documentación del algoritmo | Agrupa vectores de documentos mediante UMAP y HDBSCAN. c-TF-IDF describe grupos mediante términos. | Los nombres repetidos pueden definir tanto la proximidad como la etiqueta. Leaf puede dividir un asunto por vocero. | Mantener como referencia. Comparar EOM y leaf sobre vectores idénticos y medir concentración por actor y fragmentación. |
| [Multilingual E5, Wang et al.](https://github.com/microsoft/unilm/tree/ffe664034755ad65fdc2942f78caaf4635ce5ac2/e5), tabla de modelos | Representa cada texto con 384 dimensiones en small y 768 en base. | La recuperación multilingüe publicada no mide separación de asuntos chilenos. Nombres y truncamiento pueden dominar el vector. | A3 compara small y base con revisión fijada, mismo prefijo, límite de 256 tokens y textos enmascarados. Registrar porcentaje truncado y coste. Retener base solo si mejora según A5. |
| [BTM, Yan et al., WWW 2013](https://github.com/xiaohuiyan/xiaohuiyan.github.io/blob/975ad3b0545d79ffd9df01ddf2506a1a7afeab6b/paper/BTM-WWW13.pdf), artículo, resumen y modelo | Aprende coocurrencias de pares de palabras en el corpus y permite inferir temas de textos breves. | Apellidos, siglas y fórmulas periodísticas frecuentes generan pares recurrentes. La escasez de palabras limita la asignación. | Incluir como contraste léxico en A4. Fijar K al número de grupos de la referencia EOM en entrenamiento. Registrar extractos sin pares como ruido. |
| [STM, Roberts, Stewart y Tingley](https://github.com/bstewart/stm/blob/c1098df0e3f47896e5e2352a6ceeb801b5858d70/man/stm.Rd) y [ejemplo político](https://github.com/bstewart/stm/blob/c1098df0e3f47896e5e2352a6ceeb801b5858d70/man/gadarian.Rd), manual | Mezcla de temas por respuesta o documento. Admite covariables de prevalencia y contenido. | Incluir partido, actor o período en el ajuste podría introducir la estructura que queremos medir. | Reservar para analizar cambios de vocabulario por medio si se dispone de metadatos. Excluir del primer contraste por su objetivo y coste de diseño. |

## Comparación mínima

1. **A2 primero.** Verificar correspondencia de documentos, revisión del modelo
   y aislamiento de cachés por etapa según la [PR 3](https://github.com/bpalas/signed-networks-cleavages/pull/3).
   Recalcular la cohesión de variantes visibles antes de citarla.
2. **A3.** Mantener EOM y mínimo 50 en la muestra de 5.000. Comparar los
   dos codificadores. Repetir con nombres visibles como diagnóstico. Revisar
   ejemplos ciegos de un mismo asunto con actores distintos y de un mismo actor
   en asuntos distintos. Conservar tildes, negaciones y siglas de políticas
   públicas como AFP. Auditar por separado errores de enmascaramiento.
3. **A4.** Fijar el codificador elegido. Para aislar el agrupamiento, añadir
   k-means sobre los mismos vectores normalizados sin UMAP, con el mismo K
   que BTM. Este contraste cambia también la reducción dimensional. Para
   aislarla, repetir k-means con la misma proyección UMAP. BTM cambia toda
   la representación y sirve como comparación de sistemas completos.
4. Para BTM usar el tema de mayor probabilidad por documento con pares.
   Tanto BTM como k-means pueden asignar casi todo. Reportar cobertura
   natural y repetir a igual cobertura que EOM, reteniendo por probabilidad
   máxima o cercanía al centroide, con desempate por identificador estable.
   Informar además resultados sobre la intersección de asignados. La
   [regla A5](topic-quality.md) exige estabilidad y revisión humana incluso
   si un sistema cubre todos los documentos.

Esta es una revisión dirigida. Las fuentes técnicas verifican mecanismos y
modelos disponibles. La eficacia en extractos chilenos en español queda por
medir. El [diccionario](chile-topics.md) permite diagnosticar coincidencias
parciales, pero no cubre todos los asuntos ni reemplaza la revisión ciega.

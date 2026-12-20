# Piloto de temas abiertos · Chile v5

## Criterios fijados antes de leer los resultados de 5.000 documentos

Cruzar nombres visibles y enmascarados, selección EOM y leaf de HDBSCAN y
mínimos de 20 y 50. Las ocho variantes usan el mismo conjunto de extractos
localizables de 2014–2025. Se incluye como máximo un documento por artículo
en el ajuste de UMAP y HDBSCAN. Usar todos los años para descubrimiento.
La pregunta es si los grupos identifican asuntos que puedan seguirse en el
tiempo y compararse entre actores. Se omiten los signos en esta selección.

- Contar documentos asignados, grupos y fracción asignada al grupo mayor.
  Medir diversidad léxica mediante la proporción de términos distintos entre
  los primeros ocho de cada grupo.
- Medir cohesión como similitud coseno media entre documentos distintos del
  mismo grupo menos la media global. Usar los embeddings con nombres
  enmascarados como espacio común para las ocho variantes. Esta medida es
  descriptiva y comparte información con el entrenamiento.
- En cada grupo contar semestres, actores, parejas y fracción de documentos
  que involucran al actor más frecuente. Medir el solapamiento de actores
  entre dos grupos por el índice de Jaccard.
- Como filtro de revisión, contar grupos con al menos 30 actores, presencia
  en los tres cuatrienios y un máximo de 25 % de documentos con un mismo
  actor. Comparar cuántos documentos cubren en conjunto. Es una regla
  exploratoria para priorizar lectura. Puede descartar temas emergentes.
- Comparar con el diccionario anterior, restringiendo el diagnóstico a
  un extracto por artículo y coincidencias únicas. Para pares del mismo
  cuatrienio y grupo, medir la frecuencia de compartir etiqueta frente a
  dos documentos elegidos al azar en el mismo cuatrienio entre los asignados
  con etiqueta. Ponderar los cuatrienios por el número de pares comparables.
  El vocabulario compartido puede elevar la coincidencia. Las etiquetas
  manuales de referencia están pendientes.
- Revisar los términos y la concentración por actor antes de elegir la
  variante a ampliar. Una partición que agrupe a políticos concretos puede
  inducir artificialmente la alineación que se quiere medir.

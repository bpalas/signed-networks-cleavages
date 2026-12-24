# Piloto de temas abiertos · Chile v5

> **Corrección del 22 de diciembre de 2026.** La [auditoría](corpus-audit.md#piloto-recalculado)
> recalculó estas corridas. La cohesión de las variantes visibles y todas las
> cifras de EOM enmascarado con mínimo 20 quedan reemplazadas. El texto
> siguiente conserva el registro original.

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

## Comparación de las ocho corridas

![Cobertura temática y concentración por actor](topic-pilot.png)

Los 5.000 documentos representan 4.952 artículos. Con nombres visibles
y mínimo 20, la mediana del peso del actor más frecuente es 64,9 % para EOM
y 67,4 % para leaf. La máscara reduce ese peso a 29,6 % para leaf con
mínimo 20. Con EOM y mínimo 20 aparecen dos grupos. Uno recoge 4.889
documentos y su vocabulario mezcla cargos, partidos y elecciones.
Su similitud media excede la media global por 0,0003.

Con nombres enmascarados y mínimo 50, EOM asigna el 48,3 % de los documentos.
Nueve grupos pasan el filtro y reúnen el 40,9 % del total. Leaf asigna
el 39,5 % y doce grupos pasan el filtro. Reúnen el 34,5 % del total. En
los pares con etiqueta de diccionario, EOM y leaf muestran 46,5 % y 49,2 %
de coincidencia dentro de grupo. Las referencias por cuatrienio son
16,6 % y 17,4 %. Cada método asigna grupos a un conjunto distinto de
extractos. Se observan vocabularios de pensiones y retiros, y de estado
de excepción en la Araucanía, junto con grupos de procedimientos
legislativos, encuestas y partidos. La inspección de ejemplos y la
validación de etiquetas continúan pendientes.

Se inició la ejecución de las dos variantes enmascaradas sobre el corpus
completo, con hasta 30.000 artículos para el ajuste y mínimos de 40 y 100.
Ambas reutilizan los mismos embeddings. El piloto guardó bloques a una
velocidad conjunta de 14,5 documentos por segundo durante las dos corridas
en paralelo. A ese ritmo, codificar 312.752 extractos tomaría unas seis
horas. Se suma el tiempo de ajuste y asignación. El resultado completo
queda pendiente de la corrida.

## Archivos y reproducción

[Resumen de los ocho ajustes](topic-pilot.csv) ·
[Grupos y cobertura](topic-pilot-groups.csv) ·
[Solapamiento de actores](topic-pilot-overlap.csv)

Correr las cuatro combinaciones de `--selection` y `--mask-names` con
`--limit 5000 --minimum 20 50`, desde la raíz. Después ejecutar

```bash
python -m scripts.audit_edge_topics
```

El auditor verifica que las ocho salidas vinculen los mismos documentos
a las mismas aristas. Las asignaciones por arista y los extractos de
revisión quedan en results/edge_topics. Las tablas publicadas contienen
resultados agregados.

## Revisión a ciegas antes de proponer capas

Se prepararon dos formularios privados con 100 extractos del ajuste EOM
enmascarado de mínimo 50. Hay ocho por grupo y doce sin asignar, con
un solo extracto por artículo. El orden está mezclado. Los formularios
muestran la cita original y su contexto, y una clave aparte conserva el
grupo. Se generan con `scripts.review_topic_pilot` a partir de la carpeta
del ajuste, con destino en `data/interim/revision_piloto_abierto`.

Cada lector escribe el asunto en una frase breve y registra si el extracto
trata un asunto concreto, una persona o partido, un procedimiento genérico,
varios asuntos o si falta contexto. La valoración admite temas políticos
y de otros ámbitos. Después se concilian las etiquetas y se mide qué
fracción de cada grupo comparte el asunto predominante, cuántos casos
quedan ambiguos y qué temas aparecen entre los omitidos. Con ocho casos
por grupo, la revisión sirve para nombrar y depurar candidatos. Para
estimar precisión se necesita otra muestra.

Tras la revisión se congelarán los nombres y reglas para fusionar grupos.
Se medirá cobertura por semestre y superposición de actores en las aristas
firmadas. Para probar transferencia, una sola partición deberá predecir
dos temas reservados. La selección de capas usa texto y cobertura. Las
particiones se ajustan y evalúan considerando artículos completos, con un
contraste adicional en parejas ausentes del entrenamiento.

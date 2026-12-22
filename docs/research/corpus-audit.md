# Auditoría del corpus Chile v5 y de las corridas de temas

Evidencia de [A2](https://github.com/bpalas/signed-networks-cleavages/issues/19).
Los conteos completos están en [chile-corpus-audit.csv](chile-corpus-audit.csv) y
[chile-corpus-years.csv](chile-corpus-years.csv). Solo contienen agregados.

## Corpus

| Control | Resultado |
|---|---|
| Versión | Los dos archivos coinciden con el SHA-256 de la revisión `61fd0ca` |
| Claves | 387.946 artículos sin identificadores repetidos. Toda arista tiene texto y el mismo semestre que su artículo |
| Registros idénticos | Ninguno entre 1.336.017. Hay 7.046 que repiten artículo, signo, tipo y cita, todos con algún actor sin identificador y nombres distintos. Ninguno une a dos actores del padrón |
| Textos republicados | 9.569 artículos comparten cuerpo con otro, 6.072 copias sobrantes |
| Copias entre cuatrienios | 27 textos |
| Copias entre entrenamiento y temas reservados por titular | 39 textos, 449 artículos |
| Signo y polaridad | Concuerdan en todos los registros |

Los artículos republicados tienen identificadores distintos. Separar por
`article_id` deja pasar el mismo texto a dos particiones. Las evaluaciones
predictivas deben agrupar por cuerpo idéntico.

### Correspondencia extracto–arista

Universo de 509.461 relaciones entre actores del padrón, 2014–2025.

| La cita aparece en el cuerpo | Relaciones | Tratamiento |
|---|---:|---|
| Una vez | 382.996 | Entra, con 200 caracteres de contexto a cada lado |
| Más de una vez | 3.024 | Se excluye, contexto ambiguo |
| Ninguna | 123.441 | Se excluye. Todas tienen `quote_verbatim` falso |

Las incluidas forman 312.752 documentos de 190.344 artículos. La caché de
contextos coincide con una extracción nueva en todas las filas. **El 24,8 % de las
relaciones queda fuera del descubrimiento de temas**, casi siempre porque la
cita no es literal.

En una muestra aleatoria de 20.000 relaciones incluidas, la cita contiene algún nombre
o apellido de ambos actores en el 46,8 % de los casos. Con el contexto sube
al 71,1 %, y en el 2,8 % no aparece ninguno. Es una coincidencia de palabras. No mide si el
actor o el signo son correctos, lo que requiere lectura humana.

### Cobertura anual

| Año | Artículos | Relaciones del padrón | Con extracto | Documentos | Positivas entre firmadas |
|---|---:|---:|---:|---:|---:|
| 2014 | 8.325 | 11.323 | 77,4 % | 7.179 | 60,7 % |
| 2015 | 13.127 | 15.189 | 76,8 % | 9.568 | 58,1 % |
| 2016 | 29.022 | 38.394 | 76,9 % | 24.521 | 51,9 % |
| 2017 | 29.090 | 45.134 | 78,0 % | 30.414 | 43,8 % |
| 2018 | 19.988 | 25.186 | 74,8 % | 15.362 | 54,2 % |
| 2019 | 27.668 | 38.377 | 71,7 % | 21.834 | 48,6 % |
| 2020 | 31.702 | 44.091 | 72,4 % | 24.538 | 51,3 % |
| 2021 | 51.477 | 88.978 | 76,6 % | 53.659 | 48,1 % |
| 2022 | 41.269 | 50.286 | 74,9 % | 31.362 | 54,2 % |
| 2023 | 30.066 | 34.918 | 72,5 % | 20.855 | 48,6 % |
| 2024 | 34.380 | 41.800 | 73,0 % | 25.836 | 46,0 % |
| 2025 | 43.374 | 75.785 | 76,4 % | 47.624 | 44,2 % |

La pérdida de extractos varía poco, entre 22 % y 28 %. El volumen varía
mucho más: 2021 aporta más de siete veces los documentos de 2014, y los años con
elección presidencial (2017, 2021 y 2025) son los de menor
proporción positiva de su cuatrienio. Las comparaciones temporales deben igualar cobertura.

## Corrección de vectores y caché

Revisión de la [PR 3](https://github.com/bpalas/signed-networks-cleavages/pull/3).

- **Vectores.** La corrección funciona. Sobre las mismas corridas, medir las
  variantes visibles con vectores enmascarados reducía su cohesión entre
  34 % y 39 %. Las enmascaradas no cambian.
- **Criterio.** El [piloto](topic-pilot.md) había fijado de antemano los vectores
  enmascarados como espacio común. La PR cambia ese criterio, además del código.
  Con vectores propios, las cohesiones visibles y enmascaradas pertenecen a
  espacios distintos y no se deben comparar entre sí.
- **Caché.** La etapa rechaza otra semilla, muestra o tamaño de ajuste. Faltaba
  el dispositivo, que cambia los vectores y los grupos. Se añadió al control
  junto con pruebas.

## Piloto recalculado

Mismos 5.000 documentos, semilla 42 y versiones de `pyproject.toml`, en GPU.
[Tabla completa](topic-pilot-recalculated.csv).

| Nombres | Selección | Mínimo | Grupos publicados | Recalculados | Cohesión publicada | Recalculada |
|---|---|---:|---:|---:|---:|---:|
| Visibles | EOM | 20 | 45 | 48 | 0,017 | 0,027 |
| Visibles | EOM | 50 | 16 | 20 | 0,010 | 0,018 |
| Visibles | leaf | 20 | 50 | 50 | 0,019 | 0,029 |
| Visibles | leaf | 50 | 19 | 23 | 0,012 | 0,021 |
| Enmascarados | EOM | 20 | **2** | **23** | 0,0003 | 0,018 |
| Enmascarados | EOM | 50 | 11 | 11 | 0,015 | 0,015 |
| Enmascarados | leaf | 20 | 36 | 34 | 0,025 | 0,025 |
| Enmascarados | leaf | 50 | 15 | 15 | 0,019 | 0,018 |

**Cifras del piloto que requieren recálculo.**

- La cohesión de las cuatro variantes visibles, por la corrección de vectores.
- Todo lo dicho de la variante enmascarada EOM de mínimo 20. Los dos grupos, los
  4.889 documentos y la diferencia de 0,0003 no se reproducen.
- Los conteos y coberturas restantes cambian poco, pero dependen del entorno.
  Para EOM enmascarado de mínimo 50, los grupos que pasan el filtro bajan de
  nueve a seis y su cobertura de 40,9 % a 37,0 %.

La causa de los dos grupos queda sin identificar. No la explica el dispositivo.
En esta máquina la variante da 20 grupos en CPU y 23 en GPU, con vectores
prácticamente idénticos. Entre CPU y GPU, el índice de Rand ajustado en los
documentos asignados por ambas va de 0,91 a 0,99 en las cuatro variantes
enmascaradas. EOM con mínimos pequeños es sensible a diferencias mínimas.

## Auditorías del corpus completo

Las dos corridas usan los 312.752 documentos con nombres enmascarados, 30.000
artículos de ajuste, semilla 42 y GPU. Ninguna variante falló. EOM y leaf
comparten vectores y proyección UMAP. [Resumen agregado](topic-full.csv).

| | EOM 40 | EOM 100 | leaf 40 | leaf 100 |
|---|---:|---:|---:|---:|
| Grupos | 65 | 32 | 78 | 37 |
| Documentos asignados | 32,7 % | 33,6 % | 22,3 % | 27,2 % |
| Documentos sin asignar | 210.346 | 207.660 | 242.871 | 227.668 |
| Grupos que pasan el filtro | 16 | 12 | 17 | 13 |
| Documentos en esos grupos | 13,7 % | 18,5 % | 5,3 % | 13,7 % |
| Grupos con un actor en más del 25 % | 49 | 20 | 61 | 24 |
| Mediana del peso del actor principal | 34,6 % | 28,9 % | 34,7 % | 29,6 % |
| Cohesión sobre la media global | 0,024 | 0,021 | 0,029 | 0,025 |
| Coincidencia con el diccionario | 79,1 % | 64,8 % | 74,7 % | 74,3 % |
| Referencia al azar | 22,7 % | 21,7 % | 19,4 % | 18,7 % |

El filtro exige 30 actores, tres cuatrienios y un máximo de 25 % de documentos
con un mismo actor. **Todos los grupos descartados fallan por concentración en
un actor.** Uno en cada corrida de mínimo 40 tiene además menos de 30 actores.
Todos aparecen en los tres cuatrienios.

- **La cobertura es el límite principal.** Entre el 66 % y el 78 % de los documentos
  queda sin tema, y también el 58–71 % de los usados en el ajuste. Sumando las
  relaciones sin extracto, a lo más el 26,3 % de las 509.461 recibe un tema. En el piloto quedaba
  sin asignar cerca de la mitad con EOM. Ampliar la muestra no resolvió el problema.
- **La máscara no elimina a las personas.** Hay grupos en que un solo actor
  aparece en cerca del 80 % de los documentos, como los asociados a una comuna.
- **Pasar el filtro no garantiza un asunto.** En EOM 100 pasan pensiones
  y retiros, pero también tramitación de proyectos, partidos, campañas y
  acusaciones constitucionales. El segundo grupo más grande que pasa reúne
  vocabulario territorial amplio con una cohesión de apenas 0,005.

## Decisión

- Usar EOM con mínimo 100 como punto de partida para la lectura humana, porque
  sus grupos filtrados cubren más documentos. Es una elección para priorizar
  lectura y se tomó sin mirar signos ni poder predictivo. No fija ninguna capa.
- Reportar siempre junto a los temas el 24,8 % de relaciones sin extracto y los
  documentos sin asignar.
- Agrupar por texto idéntico, además de por artículo, al separar entrenamiento
  y prueba.
- Falta medir la estabilidad entre semillas. Los resultados describen un solo ajuste.

## Reproducción

El entorno usa los extras `clustering` de `pyproject.toml`. La primera orden
necesita el corpus privado y `data/interim/chile_context.parquet`.

```bash
python -m scripts.audit_chile_corpus
python -m scripts.cluster_edges --device cuda --limit 5000 --minimum 20 50 --mask-names --selection eom leaf
python -m scripts.cluster_edges --device cuda --limit 5000 --minimum 20 50 --selection eom leaf
python -m scripts.audit_edge_topics --size 5000
python -m scripts.cluster_edges --device cuda --limit 0 --fit-size 30000 --batch 64 --minimum 40 100 --mask-names --selection eom leaf
python -m scripts.audit_edge_topics --size 312752 --full-selection eom
python -m scripts.audit_edge_topics --size 312752 --full-selection leaf
```

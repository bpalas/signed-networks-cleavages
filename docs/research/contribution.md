# B1 · Qué evidencia aportaría el estudio

**Pregunta contrastable.** Entre actores observados, ¿una sola partición
aprendida sin dos temas anticipa el signo en ambos y conserva esa capacidad
al cambiar de período y de parejas? La oportunidad de observar una relación
se trata por separado. Un par ausente de la prensa carece de signo observado.

La contribución candidata es medir conjuntamente **alcance entre temas** y
**persistencia fuera de las parejas conocidas** bajo controles comunes. Un
eje puede transferirse hoy y perder vigencia mañana. También puede persistir
una minoría de parejas sin que exista un eje general. Presentar ambos
resultados por separado permite distinguir esas explicaciones.

## Antecedentes más próximos y diferencias comprobables

| Pregunta y fuente | Qué comparte con el estudio | Qué contrastar aquí y qué lo debilitaría |
|---|---|---|
| C1, [De Bacco et al. 2017, MultiTensor](https://github.com/cdebacco/MultiTensor/tree/2250edd434563a1cec412c9d7a5ae2aef7ccf0e6), [artículo](https://doi.org/10.1103/PhysRevE.95.042317) | La detección de comunidades, predicción de enlaces y dependencia entre capas ya se estudian juntas. Es el antecedente predictivo más próximo de esta revisión para C1. | Condicionar en parejas observadas y evaluar el signo de dos temas íntegramente reservados. Si solo funciona uno, falla la afirmación conjunta para ese par. |
| C1, [Athamnah y Aviyente 2025, SignedSC](https://github.com/SemaAthamnah/SignedSC/tree/66cdaeb96cc4280d47d4a2ecbb32b273e58af152) | Obtiene consenso en redes cerebrales multicapa con signo. SC-K suma proyectores de capas. | Estimar consenso solo con capas de entrenamiento. Si el acuerdo crece al acoplar pero no predice fuera de muestra, el consenso ajustado no demuestra transferencia. |
| C2, [Xu 2015, predicción SBTM](https://github.com/IdeasLabUT/Dynamic-Stochastic-Block-Model/blob/aa69433d908e60f04386fa85e21794d33996a041/predAdjMatSbtm.m) | Distingue formación y repetición de enlaces binarios por bloque y permite nodos inactivos. Es el control conceptual más cercano para la memoria de parejas. | Separar parejas vistas y ausentes en el entrenamiento previo, con ambos actores conocidos. Si la ventaja solo aparece en parejas repetidas, queda sin respaldo la persistencia generalizable. |
| C2, [Ghasemian et al. 2016](https://doi.org/10.1103/PhysRevX.6.031005) y [simulación local](recovery.md) | La recuperación de grupos depende del ruido y la persistencia. Referencia bibliográfica pendiente de cotejo integral. | Simular bandos fijos con el recambio y cobertura observados. Si reproducen el cambio estimado, no atribuirlo a realineamiento. |

Se consultaron las descripciones de los autores de MultiTensor y SignedSC
y la función de predicción de SBTM. Estas fuentes permiten comparar objetivos
y entradas. No establecen qué pruebas faltan en toda la literatura. Antes de
alegar prioridad, cotejar los artículos completos, en particular sus unidades
reservadas, tratamiento de ausencias, nulos y validación temporal. La
[revisión previa](prior-art.md) cubre también antagonismo y alineación.

## Decisiones que pasan a B2 y B4

- **C1.** Para dos capas a y b retirar del ajuste todo artículo que aporte a
  cualquiera de ellas. Aprender una partición con el resto y usar el producto
  de bandos para pronosticar cada signo. Informar por tema el promedio de
  sensibilidad y especificidad y su diferencia frente a cada control en las
  mismas parejas. Usar el menor de los dos efectos como resumen conjunto.
  Mantener la dependencia entre temas al remuestrear artículos. Comparar el
  eje con nulos que conserven oportunidades y márgenes, y omitir sucesivamente
  cada capa de entrenamiento para comprobar dependencia de una sola capa.
- **C2.** Congelar el eje anterior. Separar las parejas sin importar el orden
  y distinguir las ausentes del entrenamiento previo de las nunca observadas
  en todo el archivo. Comparar contra frecuencias por actor y, cuando exista,
  historial del tema. Informar por separado el pronóstico en parejas repetidas.
  La cobertura común de todos los métodos y la exclusión de actores nuevos
  delimitan la población a la que aplica la conclusión.
- **Interpretación.** Superar el nulo aporta evidencia de transferencia.
  Superar el historial propio es una afirmación adicional. Si solo se cumple
  la primera, conservar esa distinción. Con un solo signo, potencia baja o
  cobertura insuficiente, reportar indeterminación. B2 debe fijar mínimos,
  multiplicidad y reglas de decisión antes de la evaluación independiente.

El [piloto de Chile](chile-v5.md) usó titulares y tres cuatrienios. La
[PR 12](https://github.com/bpalas/signed-networks-cleavages/pull/12) ya ensaya
el contraste temporal y la [PR 15](https://github.com/bpalas/signed-networks-cleavages/pull/15)
discute el historial propio. Son antecedentes exploratorios. Para una prueba
prospectiva hay que congelar también el descubrimiento temático antes del
período evaluado. Dos transiciones y temas elegidos con todos los años
permiten una comparación retrospectiva. Por sí solos no establecen una
trayectoria general ni el anclaje externo de DF4.

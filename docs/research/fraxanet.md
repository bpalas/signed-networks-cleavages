# Redes de discusión de Fraxanet y colaboradores

## Alcance y plan de la prueba

Usamos dos tipos de evidencia. Las figuras de la autora contienen resúmenes
de DerStandard por etiqueta y de Birdwatch por ventana. La segunda parte
usa un archivo público de Birdwatch conservado por Katya Simpson. Es una
reconstrucción independiente de la plataforma en fechas solapadas con BW1.
No disponemos del archivo original de aristas y particiones de OSF ni del
corpus de hilos de DerStandard. No combinamos identificadores entre fuentes.

**Prueba exploratoria fijada antes de calcular aciertos.** Se examinó la
cobertura. Usar todas las evaluaciones de versión 1 con acuerdo o desacuerdo
explícito en enero–junio de 2021. La utilidad de una nota es otra variable.
Conservar la última evaluación por persona y nota. Cada nota se clasifica
por el motivo que registró el autor. Usar error factual, contexto faltante,
afirmación sin verificar, motivos múltiples y contenido no engañoso. Excluir
tuits con notas de clases distintas antes de separar las capas. Son tipos de
verificación, no etiquetas temáticas de contenido.

Reservar cada clase completa y predecir coincidencia entre evaluadores en
la misma nota a partir de las otras cuatro. Repetir con entrenamiento anterior
al 1 de abril y prueba desde esa fecha, excluyendo los tuits que atraviesan
el corte. Requerir al menos cinco votos de entrenamiento en dos o más clases,
y puntuar entre actores con pronóstico. Estimar mediante el consenso de
proyectores del estudio anterior. Medir acierto balanceado por nota dividida
con al menos tres votantes y promediar por nota. Publicar cobertura.
Comparar con el nulo de márgenes fijos por evaluador y nota, usando la prueba
reversible de 4.000 posiciones y Holm sobre cinco exclusiones por diseño.
Informar también un control menos restrictivo que permuta identidades dentro
de estratos de actividad y frecuencia de acuerdo en entrenamiento. En matrices
dispersas el nulo de márgenes puede no mover el estadístico.

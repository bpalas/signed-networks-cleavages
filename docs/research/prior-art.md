# Antecedentes para el estudio de dimensión temática

Revisión dirigida inicial. La pregunta para la conferencia es si una
reducción de dimensión entre temas anticipa transferencia fuera de muestra
a igual antagonismo. La media de proyectores, la razón de participación y
el seguimiento espectral tienen antecedentes. El aporte por evaluar es el
contraste entre convergencia temática, rotación conjunta y cambios de cobertura.

## Qué aporta cada línea

| Antecedente | Conexión con la hipótesis | Comparación que falta |
|---|---|---|
| [Baldassarri y Gelman, 2008, Partisans without Constraint](https://doi.org/10.1086/590649) | Distinguen la asociación entre posiciones sobre asuntos y su relación con el partidismo. | Contrastar coherencia entre temas con anclaje partidario externo. Las noticias miden interacciones reportadas, las encuestas miden opiniones. |
| [Fraxanet et al., 2024, Unpacking Polarization](https://doi.org/10.1093/pnasnexus/pgae276) | Separa antagonismo y alineación en interacciones con signo. | Medir si ejes obtenidos independientemente en distintas capas convergen a igual nivel de antagonismo. |
| [Dong et al., 2014, Clustering on Multi-Layer Graphs via Subspace Analysis on Grassmann Manifolds](https://doi.org/10.1109/TSP.2013.2296016) | Los proyectores de subespacios permiten comparar y combinar capas sin depender de la orientación de una base. | Estudiar el espectro del promedio de proyectores de rango uno como variable temporal. |
| [Mucha et al., 2010, Community Structure in Time-Dependent, Multiscale, and Multiplex Networks](https://doi.org/10.1126/science.1184819) | El acoplamiento conecta copias de nodos entre capas. | Separar el acoplamiento temporal del temático y medir la alineación antes de acoplar. |
| [Froyland, Kalia y Koltai, arXiv:2409.11984](https://arxiv.org/abs/2409.11984) | Agrupamiento espectral espacio-temporal con supra-Laplaciana. [Implementación de referencia](https://github.com/mkalia94/TemporalNetworks.jl). | Evaluar la adaptación con signo ante actores intermitentes y comparar con los ejes independientes. |
| [A Spectral Framework for Tracking Communities in Evolving Networks, arXiv:2412.07378](https://arxiv.org/abs/2412.07378) | Ajusta una geodésica de subespacios en la variedad de Grassmann. Contempla redes con signo. | Medir error de localización de quiebres abruptos frente a trayectorias graduales. |
| [Huang et al., 2019, Signed Graph Attention Networks](https://arxiv.org/abs/1906.10958) | Comparador neuronal para representaciones de redes con signo. | Igualar información de entrada y distinguir orientación supervisada de estimación sin etiquetas. |

## Verificación pendiente antes de alegar novedad

Para los dos trabajos temporales se consultaron los resúmenes disponibles.
Cotejar en los textos completos la elección del acoplamiento, el tratamiento
de ausencias y los supuestos de regularidad. Ampliar la búsqueda hacia
`issue alignment ideological constraint`, `signed multilayer subspace clustering`
y `effective dimensionality political polarization`. Registrar para cada
estudio la unidad de análisis, definición de capa, manejo de actores ausentes,
nulo y validación temporal. Priorizar trabajos que ya midan dimensión entre
capas con signo y transferencia a temas excluidos.

[Protocolo de medición](dimensionality.md) · [Revisión general del proyecto](../literature.md)

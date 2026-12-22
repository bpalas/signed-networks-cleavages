# Antecedentes para el estudio de dimensión temática

Para el diseño de Chile v5 ver [métodos de descubrimiento A1](topic-methods.md) y [contribución y contrastes B1](contribution.md).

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

## Recuperación del eje bajo ruido y persistencia

La [simulación pareada](recovery.md) separa dos fuentes de evidencia sobre el
presente. Podemos observar otros temas hoy o el mismo tema en períodos anteriores.
La comparación mantiene fijo el número de observaciones. La revisión es parcial.
En esta ampliación se consultaron documentos y bibliografías de implementaciones.
El acceso directo a arXiv y Crossref estuvo bloqueado.

| Fuente consultada | Implicación para el diseño |
|---|---|
| [Saade et al., bibliografía de BetheHessian.jl](https://github.com/alaa-saade/BetheHessian.jl/tree/c25305a4f8641592cb5795d7a9a35e01a87808ed) | Identifica *Spectral detection in the censored block model* (ISIT 2015). Es el antecedente a cotejar para la observación de productos binarios con ruido. La simulación usa grado medio fijo y un estimador distinto. |
| [Xu y Hero, Xu, Dynamic SBM Toolbox](https://github.com/IdeasLabUT/Dynamic-Stochastic-Block-Model/tree/aa69433d908e60f04386fa85e21794d33996a041) | La implementación distingue modelos de evolución de aristas y de transición de bloques. Aquí la memoria reside en los actores y se remuestrean los pares. Conviene separar ambos mecanismos en el siguiente control. |
| [Froyland, Kalia y Koltai, ejemplo del Senado](https://github.com/mkalia94/TemporalNetworks.jl/blob/dfc5a0dfd4cc127da55a76d8d0f4d595ccf3d239/docs/src/Senator.md) | La similitud de voto está entre 0 y 1. El ejemplo distingue senadores con composición variable y estados con panel fijo. Usar vínculos negativos y añadir temas exige especificar otra construcción. |
| [Athamnah y Aviyente, SignedSC](https://github.com/SemaAthamnah/SignedSC/tree/66cdaeb96cc4280d47d4a2ecbb32b273e58af152), [MLSP 2025](https://doi.org/10.1109/MLSP62443.2025.11204257) | En redes cerebrales multicapa con signo, Signed SC-K suma proyectores espectrales para estimar consenso. Esto ya cubre el principio de combinar subespacios. Falta evaluar cómo cambia la recuperación al mezclar temas discordantes y períodos antiguos. |

Dos lecturas prioritarias pendientes de verificación en texto completo son
Taylor et al., [*Enhanced Detectability of Community Structure in Multilayer Networks through Layer Aggregation*](https://doi.org/10.1103/PhysRevLett.116.228301),
y Ghasemian et al., [*Detectability Thresholds and Optimal Algorithms for Community Structure in Dynamic Networks*](https://doi.org/10.1103/PhysRevX.6.031005).
Antes de atribuir novedad, comparar los supuestos de etiquetas compartidas,
persistencia, observación del signo, límite de tamaño y presupuesto por estimador.
La hipótesis de interés es si la dependencia entre aristas y la presencia de
ejes alternativos explican que una estrategia recupere mejor los bandos aun
cuando tenga menor acuerdo medio por arista con la partición verdadera.

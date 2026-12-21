# Prioridad de construcción de redes

> Archivo de la planificación inicial de fuentes. Consultar el
> [estado de la investigación](research/status.md) para decidir qué ejecutar ahora.

> 2026-12-11. Criterio: valor para el paper × costo de construcción × riesgo
> de licencia. Plazo: 19-mar-2027.

| # | Red | Valor para el paper | Costo | Riesgo |
|---|---|---|---|---|
| 0 | Sintético con roles plantados | Imprescindible: única validación de `p_norm` | Bajo | Ninguno |
| 1 | Finanzas (correlaciones de retornos) | Alto: pregunta temporal (¿las crisis reconfiguran el eje?), espejo del hallazgo del estallido, literatura activa | Medio | Términos de la fuente de precios |
| 2 | Regulación génica (CollecTRI) | Alto: red biológica muy frustrada según Gallo et al. 2024; signo dado, sin umbral | Bajo | Licencia por recurso `[verificar]` |
| 3 | Tatoosh (ecología) | Medio: agrega un dominio, pero es pequeña (110 taxones) | Muy bajo | Bajo (Dryad) |
| 4 | Conectividad cerebral (HCP) | Alto en teoría, pero ya hay dos trabajos 2026 de balance en cerebro | Alto: preprocesamiento y términos de uso | Medio |

## Decisiones

- **Finanzas primero** entre las construidas: es la que da titular. Empezar
  con los 49 portafolios industriales diarios de la Kenneth French Data
  Library (descarga libre, uso académico habitual) para tener una red limpia
  y pequeña; luego bajar a acciones individuales del S&P 500 si el método
  rinde. Ventanas móviles; signo = signo de la correlación tras filtrar por
  significancia o por el nulo de matriz aleatoria (decidir).
- **Génica en paralelo**: casi sin decisiones de construcción, sirve para
  probar el pipeline de punta a punta.
- **Cerebro al final o fuera**: mayor costo y menor novedad.

## Abierto

- Qué es "organizador" en una red de correlaciones (¿activo que ancla un
  bloque?) y en una de regulación (¿regulador maestro?).
- Implementar primero el nulo de máxima entropía signado (Gallo et al. 2024 o
  STP de Hao et al.); todo lo demás depende de él.

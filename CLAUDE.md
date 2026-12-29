# Guía de trabajo para signed-networks-cleavages

El idioma de trabajo es el español. Escribe en español las notas científicas, los protocolos y las PR. Conserva las convenciones del código existente. Si cambia la presentación del proyecto, actualiza [README.md](README.md) y [README.en.md](README.en.md) con las mismas cifras, limitaciones y comandos.

## Línea del artículo principal

**The Geometry and Memory of Social Cleavages in Signed Networks**

¿Cuándo los conflictos de distintos temas y períodos enfrentan a los mismos bandos? La unidad de análisis es una red signada con capas de tema y tiempo. El interés está en identificar quiénes se enfrentan, en qué asuntos y durante cuánto tiempo. Una intensidad igual puede ocultar un intercambio de integrantes.

Al retomar el trabajo, revisa [qué se quiere demostrar](docs/spec.md), [qué se sabe](docs/paper/claims.md) y [qué falta](docs/paper/priorities.md). Antes de ampliar el análisis, identifica cuál de estas tres contribuciones mejora el cambio y qué resultado podría contradecirla.

1. **Definición.** Estimar una partición en datos de ajuste y comprobar, en unidades separadas, la cohesión de ambos bandos y su oposición en cada capa. La [versión estricta](docs/paper/mathematical-properties.md) exige el mismo óptimo salvo signo. Distinguirla de la continuidad de un núcleo con recambio y del anclaje en grupos externos.
2. **Geometría e identificación.** Distinguir intensidad, semejanza y dimensión efectiva. Medir error, potencia y cobertura con mecanismos conocidos. Conservar los casos indeterminados. La [semejanza del estudio 14](docs/paper/definition.md) y el [criterio estricto de 15A](docs/studies/cleavage/README.md) responden a preguntas distintas.
3. **Memoria.** Evaluar por separado la persistencia y la capacidad de anticipar dos temas futuros excluidos del entrenamiento. Comparar con tasas individuales y, al pronosticar la ventaja, con la media histórica. Un pronóstico acertado por sí solo no identifica los mismos bandos.

## Próxima decisión

El estudio 15A comprueba la regla con ejemplos sintéticos en paneles completos de 4 a 16 actores. La garantía de perturbación vale con la partición congelada. Sigue pendiente calibrar el error estadístico. El siguiente paso es [15B](docs/studies/cleavage/protocol.md), con ruido, solapamiento parcial, ejes múltiples y decisiones dependientes. Usar los períodos ya explorados de la Corte para desarrollar la prueba por expediente. Verificar si la regla se abstiene demasiado antes de elegir una réplica.

- **Corte Suprema.** Comenzar por el panel común de nueve jueces. Separar los casos consolidados antes de proyectar las relaciones. El signo mide coincidencia respecto de la mayoría judicial.
- **DerStandard.** Hay valoraciones directas de comentarios. Conservar la dirección y el artículo de procedencia. Explicitar la regla de simetrización, la selección de usuarios y el control de actividad antes de aplicar una medida simétrica.
- **Senado.** Usar 1945–1988 para desarrollar. Mantener juntos los votos de un proyecto. Preservar la [reserva temática de 1989–2016](docs/research/senate-topics.md). Parte de esos años ya se analizó agregada.
- **ONU, Parlamento Europeo y Birdwatch.** Controles de soporte y dimensión. Informar la falta de movilidad bajo márgenes fijos. Una prueba sin potencia suficiente no demuestra ausencia de clivaje.

Mantén la extracción de temas desde textos y la validación humana de Chile v5 en el [segundo artículo](docs/paper/text-and-data.md). Las siglas de hipótesis históricas y las cláusulas Cl1–Cl4 de [DF4](docs/df4.md) conservan su significado original.

## Antes de cerrar un cambio

- Identificar la afirmación G1–G6, los controles y el estado de la evidencia. Separar ejemplos sintéticos, análisis exploratorios y confirmación. Conservar los protocolos originales y documentar las revisiones posteriores.
- Fijar actores, unidades, temas, períodos, nulo, rivales, cobertura y multiplicidad antes de usar una reserva. Registrar cualquier apertura según el [plan de pruebas](docs/paper/claims.md). La ausencia de observación no equivale a una relación negativa o neutral.
- Mantener datos de origen, identificadores, asignaciones individuales y credenciales fuera de Git. Guardar las ejecuciones en `results/` y publicar solo agregados autorizados con su protocolo y limitaciones.
- Seguir la [guía de reproducción](docs/paper/repository.md). Comprobar los resultados publicados, los enlaces y las pruebas pertinentes. El [README](README.md#setup) contiene los comandos completos de CI.

Para repetir el control sintético sin descargar datos, con el entorno instalado, ejecutar desde la raíz

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-validation.yaml
.venv/bin/python -m pytest tests/test_cleavage.py tests/test_cleavage_validation.py
```

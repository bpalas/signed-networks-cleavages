# 07 · ¿Son confiables los temas y signos de Chile v5?

El [ensayo 06](../06-layers/README.md) encontró que los temas de Chile son intercambiables. Eso es
lo esperable en un clivaje integrado, y también si los temas están mal asignados. Aquí se mide cuál
de las dos explicaciones se sostiene.

## Protocolo, fijado antes de leer

**Muestra A, relaciones del ensayo 06.** 30 relaciones con signo por cada una de sus ocho capas, 15
positivas y 15 negativas, más 30 neutras como distractores. Una por noticia, sin textos repetidos ni
noticias de la muestra B. 2014–2025. Las relaciones de 2026 no se abren.

**Muestra B, taxonomía `chile-policy-v1`.** Los 220 casos ya sorteados para dos personas. Los
formularios de esas personas siguen vacíos y no se tocan.

**Lectores.** Dos modelos de lenguaje distintos leen por separado, sin ver la capa, el signo extraído
ni las respuestas del otro. Un tercero, también modelo, resuelve los desacuerdos a ciegas. **No
reemplazan a las personas** y pueden compartir errores con el extractor, que también es un modelo.

| Medida | Regla |
|---|---|
| Capa confiable | Al menos 24 de 30 relaciones tratan ese asunto, como en A5 |
| Signo confiable | Al menos 80 % de las positivas y de las negativas se confirman |
| Error grave de signo | La lectura da el signo contrario. Neutro o sin relación se cuenta aparte |
| Acuerdo entre lectores | Porcentaje y kappa, antes de resolver desacuerdos |

**Prueba de integración.** Se repite la medida del 06, cuánto suman los temas reales sobre temas al
azar, de dos formas.

1. Solo con relaciones donde el tema del titular también aparece en la cita o su entorno.
2. Con signos simulados sobre la misma red. En un extremo, todos los temas comparten bandos. En el
   otro, cada tema tiene los suyos. Las etiquetas se ensucian con el error medido en la muestra A y
   la fuerza de la división se ajusta para igualar el AUC observado.

| Resultado de la simulación con temas separados y etiquetas sucias | Lectura |
|---|---|
| Su percentil 5 supera la ganancia observada | El error de etiquetas no basta para explicar el resultado de Chile |
| No la supera | No se puede distinguir. La integración queda sin demostrar |

La taxonomía v1 no se usa para construir redes. Su propia regla lo impide hasta que la validen
personas.

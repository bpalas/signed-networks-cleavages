# 07 · ¿Son confiables los temas y signos de Chile v5?

El [ensayo 06](../06-layers/README.md) encontró que los temas de Chile son intercambiables. Eso es
lo esperable en un clivaje integrado, y también si los temas están mal asignados. Aquí se mide cuál
de las dos explicaciones se sostiene.

> **Resultado.** Los temas del titular son poco confiables: aciertan el 62 %. Aun así, ese error no
> explica el resultado de Chile. Con temas separados, la prueba habría mostrado una ganancia de 14
> puntos, y se observa 0,1. Las lecturas son de modelos. **Falta la validación con personas.**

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

## Resultados

### Temas

Acuerdo entre los dos lectores: 90 % en la muestra A (kappa 0,88) y 86 % en la B (0,83).

| Capa | Titular, ensayo 06 | Taxonomía v1 |
|---|---:|---:|
| Pensiones | **24/30** | **25/30** |
| Trabajo | **24/30** | no se midió |
| Migración | 22/30 | no se midió |
| Educación | 21/30 | 19/30 |
| Seguridad | 19/30 | 16/30 |
| Salud | 17/30 | 23/30 |
| Economía | 17/30 | no se midió |
| Constitución | 4/30 | no se midió |

En negrita, las que cumplen la regla de 24. Con el titular, 148 de 240 relaciones tratan el asunto de
su capa (62 %, IC 95 % de 55 a 68). Sube al 74 % si la palabra aparece también en la cita o su entorno
y baja al 47 % si solo está en el titular.

- El error más común es que la relación trate de campañas, cargos o acusaciones: 39 de los 92 fallos.
- En Constitución, 13 de los 30 titulares hablan de acusaciones. Sin ellos acierta 4 de 17, así que
  corregir esa palabra no basta.
- En los 100 casos al azar, la taxonomía v1 acierta 18 de las 27 capas que asigna y encuentra 18 de
  los 40 asuntos que ven los lectores.

### Signos

| Signo extraído | Confirmado | Contrario | Sin signo claro |
|---|---:|---:|---:|
| Positivo, 120 | 76 % | 1 | 28 |
| Negativo, 120 | 82 % | 3 | 19 |

Los signos casi nunca están invertidos, 4 de 240. El problema es que una de cada cinco relaciones con
signo parece neutra. Los negativos cumplen la regla del 80 % y los positivos no. `calls_on`, pedir algo
a alguien, se confirma en 6 de 20 casos. Tratarlo como neutro llevaría los positivos a 91 de 114 y los
negativos a 92 de 106. Es un ajuste visto después, que necesita otra muestra.

### ¿Integración o temas mal asignados?

Ganancia de AUC de los temas reales sobre temas al azar, en parejas inéditas.

| Escenario, con el error de temas medido | Ganancia | Percentiles 5 y 95 |
|---|---:|---:|
| **Chile observado** | **0,1 puntos** | de −0,2 a 0,6 en 12 repartos |
| Un solo bando por persona | −0,1 | −0,4 a 0,3 |
| Una de cada diez toma un bando propio en cada tema | 0,4 | −0,1 a 0,7 |
| Una de cada cinco | 1,5 | 0,7 a 2,4 |
| La mitad | 10,4 | 7,5 a 12,3 |
| Todas, temas separados | 13,8 | 12,4 a 15,4 |

Se cumple la regla fijada: **el error de etiquetas no basta para explicar el resultado.** Los
escenarios de una de cada diez y una de cada cinco se agregaron después, para conocer el límite de la prueba. No puede
descartar que hasta una de cada diez personas cambie de bando según el tema.

Con temas confirmados en la cita la ganancia es de 0,2 puntos, pero quedan 4 celdas de parejas
inéditas y varía de −1,4 a 1,1. Con todas las parejas es de 0,3 (15 celdas), igual que sin ese filtro.

## Límites

- Los lectores y el extractor son modelos de lenguaje. Un acuerdo alto entre ellos no prueba que
  acierten.
- La simulación supone bandos propios que duran todo el período. Divisiones por tema que cambian en
  dos años pasarían inadvertidas.
- Una división compartida puede ser la de gobierno y oposición. Esta prueba no la separa de un clivaje.
- Solo se leyeron relaciones extraídas. No se sabe cuántas faltan.
- La lectura muestra una relación propuesta, lo que puede inducir a confirmarla.

## Lectura con personas

`page` crea una página local, sin conexión, con las dos muestras. Contiene textos privados y se queda
en `data/interim`. Guarda el avance y descarga un CSV. `compare` lo coteja con los modelos aunque
esté incompleto, porque los casos vienen en orden aleatorio.

## Reproducción

```bash
python -m scripts.chile_validation draw
python -m scripts.chile_validation page
python -m scripts.chile_validation pending
python -m scripts.chile_validation measure
python -m scripts.chile_validation compare signos_A.csv
python -m scripts.chile_integration          # unos 4 minutos con 10 procesos
```

[Calidad](quality.csv) · [Acuerdo](agreement.csv) · [Confusión de temas](topic-confusion.csv) ·
[Observado](integration-observed.csv) · [Simulado](integration-simulated.csv)

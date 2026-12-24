# 04 · Sensibilidad al deterioro del entrenamiento

## Protocolo exploratorio previo al cálculo

Mantener las parejas y signos de prueba del [panel fijo](04.md), incluidas
las exclusiones originales por solapamiento. Alterar solo los vínculos de
entrenamiento, una vez agregados por pareja, tema y cuatrienio. Volver a
calcular grados, elegibilidad (cinco vecinos) y eje regularizado en cada
réplica. Compartir el mismo ajuste entre los dos destinos de cada origen.
No incorporar nuevas parejas de evaluación si se borra un vínculo.

- Retirar al azar el 10, 25 o 50 % en esperanza, o invertir el signo del
  5 o 10 %. Usar 300 réplicas por escenario y semilla 433. Comparar también
  los tres bloques tras igualar por muestreo sin reemplazo el número de
  parejas de entrenamiento al mínimo observado por tema de origen.
- Excluir de la red de entrenamiento los dos homónimos conocidos, cuatro
  colectivos y un cargo identificados por la tesis. Como prueba más exigente,
  excluir además las 17 etiquetas con múltiples variantes largas. Una
  variante no prueba un error y la lista de 400 etiquetas no es exhaustiva.
  Usar el archivo público de la tesis `results/analysis_entity_ambiguity.csv`.
- Promediar por igual los cuatro cruces. Medir cobertura sobre las parejas
  originales y acierto balanceado con medio punto por abstención. Descomponer
  el cambio en dos partes. Primero reemplazar los pronósticos perdidos por
  azar conservando el eje original, luego aplicar el eje reajustado en el
  resto. Informar también el acierto condicionado y su referencia original
  en idénticas parejas cuando los cuatro cruces mantengan ambos signos.
  Resumir con medias e intervalos centrales de simulación del 95 %.

Los porcentajes de perturbación son escenarios, no estimaciones del error
real. La referencia es la propia red observada. No se corrigen las etiquetas
de prueba ni se infiere cuánto mejoraría la predicción con datos perfectos.

## Resultados

La simulación reproduce los pronósticos originales de los doce cruces por
periodo antes de alterar las redes. A continuación cada bloque aporta un
tercio del promedio y cada dirección un cuarto de su bloque. La cobertura
se refiere al panel evaluable del 04, no a todas las relaciones de Chile.

| Escenario | Acierto con abstenciones | Cobertura | Cambio de acierto en las parejas que conservan pronóstico |
|---|---:|---:|---:|
| Observado | 63,7 % | 100 % | 0,0 pp |
| Retirar 10 % de vínculos | 61,6 % | 93,7 % | −1,6 pp |
| Retirar 25 % | 58,9 % | 83,0 % | −3,8 pp |
| Retirar 50 % | 53,9 % | 59,4 % | −9,4 pp |
| Invertir 5 % de signos | 60,8 % | 100 % | −2,9 pp |
| Invertir 10 % | 58,0 % | 100 % | −5,7 pp |
| Igualar vínculos por origen | 60,4 % | 88,3 % | −2,6 pp |
| Excluir siete etiquetas | 63,1 % | 97,7 % | −0,7 pp |
| Excluir las 24 etiquetas | 55,4 % | 48,6 % | +1,1 pp |

Retirar el 25 % de los vínculos cuesta 4,8 puntos en el conjunto original.
De ellos, 1,8 se deben a la pérdida de pronósticos y 3,0 al cambio de
predicción en las parejas restantes, manteniendo los pesos originales.
El cambio de −3,8 puntos de la tabla usa pesos recalculados solo sobre las
parejas que conservan pronóstico. La exclusión amplia de etiquetas deja sin
pronóstico a más de la mitad del panel. No se recomienda borrar personas
por tener variantes de nombre. Conviene resolver identidades con evidencia
textual y un padrón histórico.

### ¿Basta el volumen para explicar el máximo intermedio?

| Periodo | Observado | Igualando vínculos | Intervalo central de simulación | Cobertura |
|---|---:|---:|---:|---:|
| 2014–17 | 60,6 % | 60,6 % | 60,6–60,6 % | 100 % |
| 2018–21 | 68,5 % | 63,9 % | 57,5–69,0 % | 90,0 % |
| 2022–25 | 62,1 % | 56,6 % | 50,8–62,4 % | 74,8 % |

La ventaja del segundo bloque sobre el primero pasa de 7,9 a 3,3 puntos
y sobre el tercero pasa de 6,4 a 7,2 puntos. El primer bloque ya tenía el
menor volumen en ambos orígenes. El promedio intermedio sigue siendo el
mayor, pero el orden de los dos extremos cambia. Los intervalos describen
solo el muestreo de vínculos. No son intervalos de confianza para el cambio
político. Igualar volumen no iguala la cobertura temática ni los actores
activos. El contraste original sigue siendo incierto.

### Comparación exploratoria con Chile v5

Volvimos a estimar en la tesis un eje contemporáneo usando todos los demás
temas juntos y reservando previsión y seguridad. Aquí se usa el diseño
del [piloto de Chile v5](../chile-v5.md), distinto al de los cuatro cruces
de 04. La tabla incluye parejas repetidas. Se informa el acierto balanceado
y, entre paréntesis, el número de parejas evaluadas. Las cifras de v5
proceden de su informe previo y no se recalcularon en esta sesión.

| Periodo | Previsión tesis | Previsión v5 | Seguridad tesis | Seguridad v5 |
|---|---:|---:|---:|---:|
| 2014–17 | 67,61 % (470) | 73,37 % (549) | 55,64 % (159) | 72,86 % (266) |
| 2018–21 | 66,46 % (2795) | 74,97 % (1709) | 75,59 % (645) | 82,12 % (805) |
| 2022–25 | 64,84 % (1644) | 71,76 % (1336) | 67,51 % (967) | 84,20 % (1051) |

Si se excluyen las parejas registradas en el entrenamiento del mismo bloque,
en 2022–25 seguridad alcanza 63,90 % (223) en la tesis y 85,90 % (114) en
v5. En previsión, la tesis alcanza 61,90 % (473) y v5 58,84 % (160).
No es una comparación sobre las mismas parejas. La tesis clasifica por
macrotema, usa nombres y agrega interacciones. V5 usa titulares, actores
del padrón y mayoría por artículo antes de agregar por bloque. También
difieren los corpus. El acierto al predecir un signo observado no mide
la exactitud de su extracción.

**Próxima comprobación.** Comparar primero seguridad y previsión sobre
los mismos artículos, actores y parejas. Para ello hace falta recuperar
identificadores de artículo de la tesis, ausentes en su tabla pública, y
el padrón de equivalencias. Revisar a ciegas una muestra estratificada
por periodo y fuente, incluidos artículos sin relaciones. Medir precisión
y recuperación por separado. Si solo se dispone de v5, empezar por la
cobertura semestral y auditar luego los textos de una muestra.

## Reproducción y archivos

Con los repositorios hermanos y el entorno del [piloto](../c2-pilot.md):

```bash
export PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1
python -m scripts.topic_noise
python -m scripts.chile_quality
python -m pytest -q tests/test_topic_noise.py
```

[Simulaciones por periodo](04-noise.csv) · [Piloto contemporáneo en la tesis](04-thesis-pilot.csv)

En las simulaciones, before y after son medias de tamaños de red por origen.
lost y changed son contribuciones aditivas al cambio en score. paired y
matched_base emplean idénticas parejas con pronóstico. q025 y q975 resumen
score. En el piloto la columna p es individual, sin ajuste múltiple.

En un entorno con los dos Parquet privados de la revisión verificada de v5,
`python -m scripts.chile_quality --mode audit-v5` cuenta por semestre los
artículos sin vínculos, registros con identificadores ausentes, autorrelaciones,
citas marcadas como literales y signos discrepantes dentro de un artículo.
No emite nombres ni textos. Un artículo sin vínculos no constituye por sí
solo una omisión. `python -m scripts.chile_quality --mode v5` repite la
prueba contemporánea. El modo de auditoría se probó con datos sintéticos.
Las dos ejecuciones reales de v5 y el agrupamiento de extractos siguen
pendientes de acceso a los archivos privados.

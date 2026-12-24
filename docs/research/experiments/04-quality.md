# Calidad de los datos · Diagnóstico del experimento 04

**La cobertura cambia con el tiempo.** La fracción de interacciones con un
tema específico es máxima en 2018–21, el mismo bloque donde se observa mayor
acierto. Esta coincidencia justifica controlar el proceso de medición antes
de atribuir el patrón a un cambio político. Con tres bloques no podemos
separar esas explicaciones.

## Qué contiene la red pública

El archivo completo pasó los controles de campos nulos, duplicados de la
clave pareja–semestre–tema, orden de los extremos, autorrelaciones y
recuentos inválidos. Esto no detecta homónimos, alias ni duplicación de
noticias. En 2014–25, sin el semestre parcial de 2026, se registraron
275.061 interacciones. De ellas 173.591 (63,1 %) quedaron en «otro» y
1.666 en «no político». El resto se distribuye entre 15 temas específicos.
Esta cuenta incluye los dos temas que el 03 descartó por baja cobertura.

| Periodo | Interacciones | Con tema específico | Parejas por tema con una sola interacción |
|---|---:|---:|---:|
| 2014–17 | 54.157 | 18.060 (33,3 %) | 7.288 de 9.802 |
| 2018–21 | 101.126 | 42.538 (42,1 %) | 14.047 de 19.997 |
| 2022–25 | 119.778 | 39.206 (32,7 %) | 13.531 de 18.852 |

En los temas específicos, 34.866 de 48.651 registros de pareja, tema y
cuatrienio (71,7 %) tienen una interacción. Hay 4.492 con ambos signos,
incluidos 1.471 empates que el experimento ya excluía del cálculo del signo.
La coexistencia de ambos signos puede reflejar cambios reales de postura.

## Sensibilidad posterior del [experimento 04](04.md)

Mantuvimos los ejes y los cuatro cruces originales. Solo filtramos las
parejas de evaluación. La tabla da igual peso al acierto balanceado de cada
cruce. «Un solo signo» incluye las parejas con una sola interacción.

| Periodo | Original | Un solo signo | Parejas evaluadas antes → después | Con dos o más interacciones | Cruces que conservan ≥10 parejas de cada signo con dos o más interacciones |
|---|---:|---:|---:|---:|---:|
| 2014–17 | 60,6 % | 60,1 % | 152 → 133 | 48 | 0 de 4 |
| 2018–21 | 68,5 % | 67,6 % | 256 → 231 | 99 | 0 de 4 |
| 2022–25 | 62,1 % | 60,5 % | 264 → 218 | 112 | 2 de 4 |

Los recuentos suman observaciones por cruce y pueden repetir parejas.
Excluir signos mixtos mueve el promedio menos de 1,6 puntos por bloque y
mantiene los cuatro cruces elegibles. No corrige posibles errores en el
entrenamiento ni valida signos aislados. Al exigir repeticiones se pierde
la comparación temporal. Dos interacciones pueden proceder del mismo
artículo. El CSV incluye cifras descriptivas para subconjuntos pequeños.
Consultar la columna eligible antes de interpretarlas.

## Qué se sabe de la extracción

El apéndice C de la tesis (repositorio signed-cleavage-chile, archivo
`thesis/Appendices/03_ValidacionExtraccion.tex`, extracción A) compara contra
una referencia adjudicada por modelos en 83 artículos elegidos por dificultad.
La extracción original cubría 23. Sin distinguir dirección recuperó el 48,8 %
de las relaciones de referencia en esos 23 artículos. La precisión fue de
45,2–47,2 % según el manejo de duplicados. Las discrepancias pueden incluir
omisiones de la referencia. En el cotejo dirigido, las 46 coincidencias con
signo definido en ambos lados coincidieron en el signo. La muestra no permite
estimar tasas de error para todo el corpus ni por periodo.

**Siguiente control.** Seleccionar artículos al azar por periodo y medio,
incluidos artículos sin relaciones extraídas y casos «otro». Dos lectores
independientes, sin ver las predicciones, deberían identificar actores,
relaciones, signos y temas. Medir omisiones y falsas detecciones por separado
y repetir el análisis con cobertura comparable. Se necesitan los textos
originales para evaluar la extracción de la tesis. Chile v5 permitiría una
réplica con otra extracción.

## Reproducción

Con los datos del [piloto](../c2-pilot.md) y el CSV de cruces de 04,
ejecutar desde la raíz `PYTHONPATH=python:. python -m scripts.topic_quality`.
El programa verifica que reproduce los 12 aciertos y tamaños de muestra
originales antes de aplicar los filtros.

[Cobertura](04-quality-coverage.csv) · [Resumen](04-quality-summary.csv) · [Detalle por cruce](04-quality-detail.csv)

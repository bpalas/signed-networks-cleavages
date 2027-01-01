# Estudio 16 · DerStandard · Transferencia con cambios de posición

**La partición de 2019 T1 conserva capacidad predictiva incluso cuando cambia la asignación estimada de muchos votantes.** En el último trimestre de archivo de 2021, al reservar política nacional e internacional, las dos particiones discrepan en **207 de 739** personas comunes, un 28,01 %. La predicción congelada supera al nulo de márgenes fijos en al menos 12,37 puntos porcentuales y a las tasas individuales en al menos 16,08 puntos en ambos temas.

Es un [análisis secundario exploratorio](forum-protocol.md) de resultados publicados del [foro de DerStandard](https://doi.org/10.82201/RVQGUG). Se ejecutó con los agregados disponibles. No se descargaron microdatos ni se reestimaron particiones. Los hallazgos describen dos redes distintas.

## 1. Coincidencia entre votantes

Las dos particiones se estimaron en los mismos cuatro temas de entrenamiento, en fechas distintas. Cada una de las dos secciones restantes se evaluó por separado. El grupo de comparación se restringe a personas presentes en el origen y en el destino. Su composición cambia entre trimestres. Cada trimestre se cuenta una sola vez por par de secciones.

| Secciones excluidas | Trimestres que cumplen | Mayor discrepancia de posición con transferencia | Parejas con producto de signos distinto en ese trimestre | Mínima ventaja sobre nulo / tasas en ese trimestre |
|---|---:|---:|---:|---:|
| Nacional e internacional | 11/11 | 28,01 % | 40,38 % | 12,37 / 16,08 pp |
| Deporte y web | 10/11 | 20,84 % | 33,04 % | 2,66 / 5,22 pp |

[Datos por trimestre](forum.csv). Los máximos se observan en 2021 T4. Para cumplir se exige en ambos temas un valor p conjunto ajustado por Holm de hasta 0,05 en la familia de 22 comparaciones, al menos dos puntos de ventaja sobre el nulo y mejora respecto de las tasas del origen. El valor p ajustado es 0,022 en las 22 comparaciones. Solo deporte y web en 2021 T1 fallan el margen mínimo con 1,85 puntos. Allí la discrepancia de posiciones fue del 14,67 %, menor que la de 2021 T4, cuando sí se supera el criterio. La discrepancia por sí sola no determina el acierto.

**Qué representa el 40,38 %.** Tras orientar las etiquetas, 207 personas tienen posiciones estimadas distintas y 532 la misma. Se invierte la relación de bando en 207 × 532 = 110.124 de las 272.691 parejas posibles. Es una cuenta combinatoria que incluye parejas sin observación conjunta. El acierto se calcula en comentarios evaluables y promedia por hilo. Las dos medidas tienen distintos denominadores.

**Qué no se puede inferir.** La distancia compara dos estimaciones que incluyen error de medición. En 2021 T4 la concordancia al dividir los artículos de una misma fecha supera a la de mitades de fechas distintas en 13,80 puntos en el análisis de política. Esa diferencia tampoco estima directamente cuántas personas cambiaron de opinión. El 28,01 % es un caso observado en un panel seleccionado. No constituye un umbral de tolerancia, no cuantifica entradas ni salidas del foro y no demuestra que una misma partición sea óptima.

La concordancia original excluye las abstenciones, pero los agregados solo publican el tamaño del panel común. En 8 de 22 comparaciones varios denominadores son compatibles con el redondeo a seis decimales. La tabla conserva las cotas de clasificados y de discordancia entre parejas. En las dos filas de 2021 T4 el denominador identificado es 739.

## 2. Votos directos hacia autores

En las [16 secciones](forum-direct.csv) la alineación ajustada por tasas supera el máximo de diez permutaciones por actividad al excluir el tema. También es positiva al aplicar los bandos de los archivos de 2014–2017 a 2018–2021. En 9 de 16 secciones la discrepancia de posiciones al retirar el tema supera la de retirar al azar un volumen esperado equivalente. El mayor exceso se da en web, con 5,58 % frente a 3,25 %, una diferencia de 2,33 puntos.

Estas tasas comparan distintos ajustes sobre los mismos años. Se trata de sensibilidad a retirar una sección, **no de recambio temporal**. Las diez permutaciones y la única retirada por volumen de cada sección son referencias descriptivas. El [análisis original](../../research/derstandard-align.md) seleccionó usuarios recurrentes y ajustó las tasas retrospectivamente. El voto al autor puede expresar simpatía personal. La fecha del archivo tampoco garantiza el orden de emisión del voto.

## Reproducción

Con el entorno Python del repositorio, sin conexión y desde la raíz, ejecutar

```bash
PYTHONPATH=python:. .venv/bin/python scripts/studies/forum16.py results/turnover
.venv/bin/python -m pytest tests/test_forum16.py
```

El [programa](../../../scripts/studies/forum16.py) usa las tres tablas descritas en el [protocolo](forum-protocol.md). Las [pruebas](../../../tests/test_forum16.py) verifican las cotas, la simultaneidad y la reproducción de ambos CSV. La prueba estricta de [15A](../../paper/mathematical-properties.md) requiere matrices por capa y no puede aplicarse a estos agregados.

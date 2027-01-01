# ¿Cuánto pueden cambiar los bandos?

**Resultado de desarrollo.** En la Corte la misma partición gana en las cuatro capas pero es sensible a retirar un solo caso. En el Senado hay alineación pese a que la partición de ajuste pierde en cada capa. En DerStandard hay transferencia con discrepancias apreciables. La identidad exacta, la continuidad aproximada y la utilidad predictiva son tres afirmaciones distintas.

[Protocolo de la Corte](protocol.md) · [Foro](forum.md) · [Protocolo del Senado](senate-protocol.md) · [Fuentes y acceso](../../paper/datasets.md)

## 15B · Cuándo falla el criterio estricto

En 21 condiciones de 400 réplicas cada una se simularon votos sobre la participación y los tamaños de mayoría reales, con nueve jueces y cuatro capas de prueba. Las asignaciones son simuladas. La fuerza es la probabilidad de favorecer un bando al escoger a los disidentes de un caso. El generador conserva los totales por decisión, permite variar los de cada persona y utiliza bloques de tres casos con sorteos compartidos en el control de dependencia.

| Fuerza | Identidad recuperada sin cambios | Intervalo de Wilson del 95 % | Hasta un cambio admitido cuando se planta uno | Hasta un cambio admitido cuando se plantan dos |
|---|---:|---:|---:|---:|
| 0,35 | 230/400 | 52,6–62,3 % | 285/400 | 1/400 |
| 0,65 | 395/400 | 97,1–99,5 % | 395/400 | 0/400 |
| 0,90 | 400/400 | 99,0–100 % | 400/400 | 0/400 |

Cada éxito estricto exige que el candidato estimado con cuatro áreas de ajuste gane en los cuatro destinos, tenga cohesión en ambos bandos y oposición entre ellos. El acierto respecto de la asignación plantada en el ajuste se informa por separado. Las tasas de la tabla cuentan todas las réplicas, incluidas las indeterminadas. [Curvas de cero a cuatro cambios, cobertura e intervalos](15b.csv).

- Con cambios plantados la regla estricta no dio positivos en las 12 condiciones de recambio no nulo. Cero de 400 todavía permite un límite superior de Wilson de aproximadamente 0,95 % por condición.
- Con señal 0,65 e integrantes constantes, compartir sorteos en bloques bajó la recuperación del 98,75 al 74 %. Cuando la señal cae de 0,90 a 0,35 entre períodos, la recuperación fue 333/400. No se alcanza el objetivo de 80 % de manera general.
- Sin señal, con propensiones individuales fijas, con temas cruzados o con mezcla de ejes no hubo positivos estrictos. En el control de propensiones, el coseno crudo superó el corte de 0,5 en las cuatro comparaciones con ajuste disponible en 377 de 400 réplicas. Ese diagnóstico geométrico carece de los controles del estudio 14. La mezcla tampoco tiene una única respuesta verdadera sobre el eje dominante.

## 15C · Corte Suprema, 1995–2004

Con 82 casos de ajuste en cuatro áreas ajenas a las evaluadas se obtiene una partición de cinco y cuatro jueces. En 242 casos de prueba se mantiene como óptimo único en las cuatro capas al controlar participación y reparto de votos por caso. El [margen mínimo](15c-capas.csv) es **0,003842**. La regla del [estudio 14](15c-comparacion14.csv) también declara semejanza en las cuatro comparaciones en sus tres ejecuciones, que reutilizan los mismos casos.

| Capa | Casos | Margen | Retiradas de un caso que cambian el veredicto |
|---|---:|---:|---:|
| Derechos civiles 1995–1999 | 63 | 0,023815 | 0 |
| Penal 1995–1999 | 77 | 0,075743 | 0 |
| Derechos civiles 2000–2004 | 37 | 0,003842 | 16 |
| Penal 2000–2004 | 65 | 0,091983 | 0 |

**Incertidumbre de la estimación.** Al [remuestrear expedientes](15c-remuestras.csv) y volver a ajustar, 961 de 1.000 remuestras recuperan la partición inicial. Solo 365 satisfacen la regla estricta en todas las capas. Hasta una discrepancia por capa da 706, hasta dos da 731 y solo 733 permiten medir el radio completo. Las otras 267 no tienen los cuatro óptimos locales admisibles. La cifra de 70,6 % mide estabilidad bajo remuestreo. No estima la probabilidad de existencia de un clivaje ni el número de jueces que cambiaron realmente.

**Control por juez y caso.** El [análisis completo](15c-resumen.csv) es indeterminado en las tres trayectorias. Como diagnóstico posterior, [ocho de las 36 parejas](15c-soporte.csv) de federalismo quedan inmóviles en el ajuste. Una persona no registra disidencias en esos casos. No se sustituyen entradas desconocidas por cero. Al [congelar el candidato del análisis principal](15c-congelado.csv) y controlar ambos márgenes solo en evaluación, las tres trayectorias dan identidad. Esta última comprobación y la [retirada de expedientes](15c-influencia.csv) de la tabla se añadieron después de ver el resultado. No rescatan la identificación del ajuste con ambos márgenes.

## 16 · Dos contrastes de alcance

**Senado, 1985–1988.** El [análisis](senate16.csv) se basa en votos de Schoch y Brandes y descripciones de CP_2021. Se cotejaron fechas y totales publicados de las dos fuentes. Esos totales difieren del recuento restringido a códigos 1 y 6. Para el filtro del 5 % se recalcularon con esos dos códigos. El número de proyecto se recuperó del texto. No hubo acceso a las etiquetas de Policy Agendas. La sensibilidad por palabras clave es exploratoria.

| Dos congresos, cuatro capas por diseño | Panel de 115 | Proyectos de ajuste | Diferencias de posición | Mayor p de permutación |
|---|---:|---:|---:|---:|
| Enmiendas y aprobación | 83 | 16 | 8–25 de 83 | 0,000151 |
| Economía y defensa por léxico | 84 | 59 | 3–16 de 84 | 0,00000000309 |

La partición de ajuste queda contradicha en las ocho capas bajo la puntuación observada. Las particiones de cada capa se parecen a la de ajuste más que bajo una reasignación uniforme que mantiene tamaños. La [cota espectral](senate-protocol.md) certifica la solución local en cuatro de ocho capas. En las otras cuatro la heurística puede no encontrar el óptimo. Los dos diseños comparten proyectos, seleccionan por participación futura y no controlan partido ni tasas individuales. No son dos réplicas independientes ni refutan toda posible división común.

**DerStandard.** En [agregados ya publicados](forum.md), el reparto de 2019 T1 sigue prediciendo coincidencias en ambas secciones políticas en 11 de 11 trimestres. En 2021 T4 discrepa del contemporáneo en 207 de 739 posiciones estimadas. Eso altera la relación de bando del 40,38 % de todas las parejas posibles, no necesariamente de las observadas. El contraste separado de votos directos sobre comentarios cubre 16 secciones. No se reestimaron las redes individuales. La discrepancia mezcla cambios y error de estimación.

## Qué puede formalizarse

El [lema de 15A](../../paper/mathematical-properties.md) es determinista. Con panel fijo, el mínimo sobre cortes certifica unicidad y resistencia a perturbaciones. Para nueve actores, una sola diferencia cambia 8 de 36 relaciones de bando. En general la fracción es $2k(n-k)/(n(n-1))$. Esta identidad permite fijar un presupuesto interpretable de relaciones que pueden variar antes de evaluar otra muestra.

El radio máximo por capa no define por sí solo una identidad social. Dos capas pueden apartarse del ajuste en una persona distinta y discrepar entre ellas en dos. La cercanía con tolerancia positiva no es transitiva. Hay que informar también la unión de discrepancias, la cobertura y el error de estimación. La entrada y salida de personas de un panel es otra pregunta.

Lean podría verificar la identidad de cortes y la cota espectral. La validación pendiente depende de la medición, los modelos nulos y la composición de la muestra. Priorizar una réplica independiente que fije de antemano la tolerancia sustantiva y mida el ruido con expedientes separados dentro de cada capa. Contrastar el recambio observado con ese ruido y con el esperado por azar antes de asignarle significado social.

## Reproducción

Con el [entorno del repositorio](../../../README.md#setup), ejecutar desde la raíz

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/turnover.yaml
.venv/bin/python -m pytest tests/test_turnover.py tests/test_forum16.py
```

El [ejecutor](../../../configs/experiments/turnover.yaml) corre en orden [15B](../../../scripts/studies/turnover.py), [15C](../../../scripts/studies/court15c.py), [foro](../../../scripts/studies/forum16.py) y [Senado](../../../scripts/studies/senate16.py). Escribe resultados y manifiesto en `results/turnover/`. Requiere SCDB y las copias del Senado en caché o acceso a sus descargas. Las pruebas unitarias usan casos sintéticos y tablas del repositorio.

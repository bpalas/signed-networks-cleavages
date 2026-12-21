# ¿Cayó la dimensión más de lo esperable con un eje persistente?

El [piloto](pilot.md) estimó dos direcciones distintas de cambio según la
normalización. Para evaluar la **caída** usamos el cambio 2021 menos 2020
en cada terna y su media simple, calculada en cada réplica conjunta.
La variante regularizada es la candidata elegida en el [estudio de potencia](power.md)
sobre estos mismos datos. El análisis es exploratorio.

## Resultado exploratorio

| Cambio medio en cinco ternas | Observado | Nulo | 95 % central del nulo | p de caída | Falsas alarmas | Potencia |
|---|---:|---:|---:|---:|---:|---:|
| Regularizado | −0,551 | −0,333 | [−0,676 · 0,046] | 0,113 | 7 % | 87,5 % |
| Estándar | +0,349 | +0,307 | [0,120 · 0,519] | 0,666 | 6 % | 11,5 % |

Ambas direcciones observadas caben en sus referencias. La reducción media
del 55 % del exceso en el [análisis anual](power.md) era descriptiva.
El contraste conjunto deja abierta la pregunta de una convergencia general.

La única terna con q inferior a 0,05 es **pensiones, proceso constituyente
y salud** con regularización. En 30 actores, la dimensión pasó de 2,130 a
1,404. El nulo esperaba un aumento de 0,286. Ninguna de las 999 réplicas
cayó tanto (p = 0,001, q = 0,010). Las correlaciones absolutas entre
posiciones centradas indican dónde se concentra el cambio:

| Par de temas | 2020 | 2021 |
|---|---:|---:|
| Pensiones y proceso constituyente | 0,275 | 0,687 |
| Salud y proceso constituyente | 0,284 | 0,776 |
| Pensiones y salud | 0,675 | 0,794 |

Al excluir uno a uno a los 30 actores del cálculo de correlaciones,
manteniendo las posiciones ya estimadas, el cambio varía entre −0,874 y
−0,612. Es una comprobación descriptiva de influencia en el panel.
La versión estándar da +0,104 para esta terna. El control regularizado
produjo 18 falsas alarmas en 200 ensayos al nivel nominal del 5 %.
La dependencia del método, la selección exploratoria y la incertidumbre
de calibración aconsejan replicar el hallazgo con datos reservados.

## Referencia condicional

1. Unir las cinco ternas por nombres de actores y deduplicar las capas
   compartidas. Quedan 1.778 actores, 7.336 parejas y 9.333 observaciones
   de pareja, tema y año. Cada observación aporta su signo una sola vez al
   estimar los lados del eje persistente con el vector propio dominante
   de la suma de las diez adyacencias.
2. Para cada pareja, registrar en cada capa si su signo coincide (+1)
   o discrepa (−1) con el producto de sus lados. El cero indica ausencia.
   Agrupar parejas con la misma presencia en los cinco temas y dos años.
   Hay 237 patrones, de los cuales 109 contienen una sola pareja.
3. Permutar historiales completos de coincidencias y discrepancias dentro
   de cada patrón. Multiplicar los historiales reasignados por el producto
   de lados de la pareja receptora. Así se mantienen las topologías,
   el número de errores por capa y la distribución conjunta de errores
   entre temas y años. La tasa de error por actor puede variar.
4. Reestimar los ejes de las capas en cada réplica y medir su dimensión
   sobre los actores con grado mínimo tres en todas las capas de su terna.
   Calcular la fracción de los 999 cambios simulados iguales o inferiores
   al observado, con corrección de una unidad. Los percentiles 2,5 y 97,5
   describen el nulo. El ajuste Benjamini–Hochberg abarca los diez contrastes
   de panel (cinco ternas por dos métodos). Las dos medias conjuntas se
   reportan aparte.
5. Usar 200 simulaciones adicionales para medir falsas alarmas y sensibilidad
   al nivel nominal de 5 %. Para simular una convergencia fuerte, cambiar
   aleatoriamente el lado de cada actor con probabilidad 1/2 por tema en 2020.
   En 2021 todos los temas siguen el mismo eje generador. El producto de
   signos por nodo transforma exactamente las posiciones antes de centrarlas,
   como en el [control de potencia](power.md).

El eje generador queda fijado a su estimación conjunta. La simulación
supone intercambiabilidad de historiales dentro de cada patrón. Los resultados
dependen de ese supuesto y de la selección de actores por cobertura. Las
falsas alarmas simuladas evalúan el modelo condicional, sin incorporar
incertidumbre por estimar el eje, escoger el método o seleccionar las ventanas.
El nulo anual anterior ajustaba ejes por separado y generaba errores
independientes. Aquí una misma pareja puede mantener desacuerdos recurrentes.

## Reproducción

Desde la raíz, tras [exportar los cinco paneles](pilot.md#reproducir-desde-la-raíz):

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.temporal_null data/processed/chile_panels/chile-2020-*.edges.arrow > results/temporal-null.csv
```

[Código](../../scripts/temporal_null.py) · [Resultados por terna y conjunto](temporal-null.csv)

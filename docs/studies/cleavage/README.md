# Estudio 15A · ¿Persisten exactamente los mismos bandos?

**Ejemplos sintéticos de desarrollo para G2.** Comprobamos si una partición estimada por separado mantiene cohesión en ambos bandos, oposición entre ellos y una ventaja estricta frente a cualquier reasignación en dos temas y dos períodos. El [criterio matemático](../../paper/mathematical-properties.md) fija la población y la escala. El [protocolo](protocol.md) describe el cálculo y sus límites.

## Qué ocurrió

| Historia | Margen mínimo | Veredicto sobre la partición de ajuste |
|---|---:|---|
| Mismos bandos en las cuatro capas | $1/3$ | Compatible |
| Cada tema enfrenta a bandos distintos | $-1/2$ | Contradicción |
| Ambos temas cambian de bandos en el segundo período | $-1/2$ | Contradicción |
| Solo cambia una capa | $-1/2$ | Contradicción |
| Una capa sin señal | $0$ | Indeterminado |

[Resultados por escenario](synthetic-results.csv) · [Nulo de una capa](single-layer-null.csv)

Un margen negativo contradice esa partición concreta. Puede haber otra división o persistir un núcleo más pequeño. Un empate, un margen insuficiente o una pareja sin soporte impiden dar una conclusión positiva. La capa sin señal de la tabla tiene acuerdos exactamente iguales a los esperados. La ausencia de datos se comprueba por separado en las [pruebas](../../../tests/test_cleavage.py).

En una capa perfecta, 20 de las 1.860 tablas compatibles con los márgenes alcanzan el margen máximo para el candidato fijado. La cola exacta es $1/93$ bajo ese nulo uniforme. Se trata de una capa sintética. Quedan pendientes la calibración conjunta y la comprobación en votos reales.

## Reproducir las tablas

Seguir la [instalación de Python](../../../README.md#reproducir-el-estudio-15a). El experimento es determinista y no requiere Julia ni fuentes externas.

```bash
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-validation.yaml
.venv/bin/python -m pytest tests/test_cleavage.py tests/test_cleavage_validation.py
```

El [script](../../../scripts/studies/cleavage_validation.py) guarda las dos tablas en `results/cleavage-validation/`. El ejecutor añade `run.json` y el registro de consola. La [prueba de reproducción](../../../tests/test_cleavage_validation.py) compara las tablas regeneradas con las publicadas.

## Usar matrices propias

La [implementación](../../../python/signed_roles/cleavage.py) admite matrices simétricas de 4 a 16 actores, con los mismos actores en el mismo orden. En el ejemplo los signos son ideales. Con datos propios hay que construir cada entrada como exceso de acuerdo respecto de una referencia explícita y mantener la misma escala. Separar el ajuste de la evaluación antes de construir las matrices.

```python
import numpy as np
from signed_roles.cleavage import estimar, evaluar

ajuste = np.outer([1, 1, -1, -1], [1, 1, -1, -1])
z = estimar(ajuste)
a = np.outer([1, 1, -1, -1], [1, 1, -1, -1])
b = np.outer([1, -1, 1, -1], [1, -1, 1, -1])
capas = {("X", 1): a, ("Y", 1): a, ("X", 2): a, ("Y", 2): b}
salida = evaluar(z, capas, tolerancia=0.0)
print(salida["estado"], salida["capa_critica"])  # contradicción ('Y', 2)
print(salida["detalle"]["Y", 2]["corte_critico"])  # [1, 2]
```

El corte crítico identifica, con índices desde cero, un conjunto cuyo cambio de bando da la menor ventaja por pareja afectada. También se puede invertir el conjunto complementario. Consultar las dos medias internas, la oposición y la ventaja mínima en `detalle` para localizar la condición que falla.

Usar `NaN` cuando no se pueda estimar una pareja y `None` para una capa declarada sin observaciones. La diagonal se ignora. Incluir todas las claves previstas, incluso si falta un período entero. El programa desconoce los temas o períodos omitidos por completo y no verifica las identidades de las filas. La tolerancia es un presupuesto de perturbación por entrada, en la escala de la matriz. No es un nivel de significación.

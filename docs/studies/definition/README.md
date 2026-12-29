# Estudio 14 · ¿La medida reconoce una división compartida?

**Lectura actual.** La tabla histórica evalúa un clasificador de semejanza. El [objeto propuesto](../../paper/definition.md) exige además una partición común con signos verificados. Siguen pendientes la calibración del nuevo muestreo y una regla de alcance.

**Regla escrita antes de la evaluación.** La medida se desarrolló con simulaciones de otras semillas. La evaluación usa simulaciones nuevas sobre la participación y los márgenes de la Corte (2 cortes) y la ONU (4 cortes).

- **Fuerza presente** si $p\le0{,}05$ frente a 39 tablas con los mismos márgenes por tema y período.
- **Misma división** si ambas fuerzas están presentes y el parecido es al menos 0,5. **Distinta** si es menor. **Indeterminado** en otro caso.

Se compara cada pareja de temas, cada tema con el resto y cada período con el siguiente. La historia reúne los períodos previo y de origen.

| Criterio, por sistema y tipo de comparación | Límite |
|---|---:|
| Fuerza declarada cuando no hay división | 10 % como máximo |
| Entre decisiones sobre divisiones distintas, llamadas «misma» | 10 % como máximo |
| Entre decisiones sobre la misma división, llamadas «misma» | 90 % como mínimo |

La **cobertura**, proporción de comparaciones decididas, se informa sin límite. El umbral 0,5 supera la referencia ideal de 0,47 para un cambio de peso 80/20 con diagonal. La estimación empírica puede rebasar ese umbral.

---

# Resultado

**En la Corte hay señal en las comparaciones decididas, con cobertura parcial. En la ONU la cobertura entre temas es insuficiente.** Las cifras juntan todas las simulaciones con respuesta conocida.

| Sistema | Comparación | Misma división, llamada «misma» | Distinta, llamada «misma» | Fuerza falsa | Cobertura, misma / distinta |
|---|---|---:|---:|---:|---:|
| Corte | Temas entre sí | 98 % | 2 % | 3 % | 45 % / 44 % |
| Corte | Tema y resto | 99 % | 2 % | 4 % | 63 % / 48 % |
| Corte | Períodos | 100 % | 6 % | **10,2 %** | 86 % / 100 % |
| ONU | Temas entre sí | **67 %** | 0 % | 3 % | 3 % / 1 % |
| ONU | Tema y resto | **75 %** | 10 % | 5 % | 15 % / 5 % |
| ONU | Períodos | 99 % | 0 % | 3 % | 79 % / 16 % |

En negrita, lo que incumple un límite. Son 16 réplicas por caso en la Corte y 8 en la ONU, donde solo se simularon los casos sin división, estable, fragmentado y giro.

- **El 10,2 % de la Corte supera el límite de 10 %.** Se midió otra vez, después de verlo, con 500 simulaciones y otra semilla: 5,1 % (error estándar 0,6 %), igual al nivel nominal. El segundo resultado es compatible con variación muestral y conserva el incumplimiento de la primera evaluación. En esas simulaciones la fuerza apareció en ambos períodos a la vez en menos del 1 %.
- **Cambio de peso.** En la Corte, el 12 % de los cambios 80/20 se llama «misma división». Su parecido mediano es 0,33 y 0,29, por debajo del 0,47 teórico.
- **Pocos votos inflan el parecido.** Con la misma división la mediana va de 1,0 a 1,4. Usarlo para decidir, no como porcentaje.
- **En la ONU casi no hay decisiones entre temas.** Las pocas que hay se equivocan un tercio de las veces cuando la división es la misma. No se interpreta la transversalidad de sus votos reales.

## Votos reales ya explorados

Descriptivo. Cada cálculo se repitió tres veces con otras tablas de comparación. [Corte](real-scotus.csv) y [ONU](real-un.csv).

- **Corte, historia hasta 1999.** Las 15 parejas de temas dan «misma división» en las tres repeticiones.
- **Corte, historia hasta 2011.** Se decide el 56 % de las comparaciones y todas dan «misma». El área judicial queda indeterminada con todas las demás, salvo una repetición con derechos civiles.
- **Entre períodos.** «Misma división» en todos los cortes de la Corte y la ONU.

## Qué cambió frente al primer intento

El primer intento (commit `c591320`) partía cada tabla en mitades y juntaba temas en una sola tabla. Eso último confundía una tendencia que varía por tema con una división. Ahora cada tema y período conserva sus propios márgenes, el peso de cada pareja depende de cuánto puede moverse, y cada bloque histórico sortea el lugar de la tabla observada en su propia cadena.

## Límites

Dos bandos, decisiones independientes y divisiones casi ortogonales. Faltan tres bandos, solapes intermedios y votaciones encadenadas. Europa no se evaluó.

## Revisión del muestreo de varias tablas

Las tablas originales de arriba se reproducen con `--legacy`. Una posición aleatoria en una trayectoria reversible permite un contraste de rango por bloque. Al colocar primero la tabla observada de cada bloque y sumar sus recorridos con posiciones diferentes, esa justificación no se traslada automáticamente al estadístico conjunto.

En la versión predeterminada cada bloque parte de una tabla intermedia alcanzada con la transición reversible a fuerza cero. Desde ella se generan ramas independientes del mismo largo. Bajo el nulo uniforme por bloque e independencia entre bloques, condicionando a las tablas intermedias, las observaciones y las comparaciones son intercambiables. La suma por índice preserva esa simetría. Los empates hacen conservadora la prueba. La calibración ante dependencia entre decisiones sigue pendiente.

**Comprobación descriptiva posterior.** Recalculamos solo los dos cortes ya abiertos de la Corte, con tres repeticiones cada uno. La [tabla nueva](hub-scotus.csv) conserva 45 de 45 comparaciones entre temas decididas hasta 1999. Hasta 2011 pasan de 25 de 45 a 29 de 45. Todas las decididas reciben «misma». Cada tema y par se repite en las tres corridas. Esta comprobación no recalibra las simulaciones históricas.

```bash
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/division_trial.py results/division-review --system scotus --origins 0,1 --workers 1 --reps 0
```

Para reconstruir las tablas históricas de simulaciones y votos originales, usar un directorio separado. El recálculo adicional de 500 simulaciones no forma parte de estos comandos.

```bash
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/division_trial.py results/division-legacy --system scotus --origins 0,1 --legacy --reps 16
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/division_trial.py results/division-legacy --system un --origins 0,1,2,3 --legacy --reps 8 --cases tendencies,stable,fragmented,turn
```

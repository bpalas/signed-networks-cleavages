# Experimento 02 · Comparación en parejas comunes

## Diseño previo al cálculo

Análisis exploratorio sobre la misma red pública del [piloto](c2-pilot.md).
Seleccionar por tema las parejas de 2022–25 sin registro en 2014–21, incluso
contando empates como antecedentes. Comparar ambos ejes congelados solo donde
ambos predicen. Medir el cambio de acierto balanceado (reciente menos antiguo)
y la diferencia de cambios (seguridad menos previsión). Separar correcciones
y errores introducidos. Repetir quitando un actor cada vez de la evaluación.
Para intervalos descriptivos del 95 %, ponderar cada pareja por el producto de
dos pesos exponenciales independientes por actor, compartidos entre temas y
modelos (9999 réplicas, semilla 429). Mantener fijo el entrenamiento.

## Resultados

| Tema | Parejas comunes / nuevas | Eje 2014–17 | Eje 2018–21 | Cambio en puntos e intervalo del 95 % |
|---|---:|---:|---:|---:|
| Previsión | 176 / 1489 | 68,2 % | 62,5 % | −5,7 [−22,2 a +11,2] |
| Seguridad | 114 / 801 | 54,0 % | 56,3 % | +2,3 [−14,4 a +16,0] |

En previsión, el eje reciente corrige 27 errores e introduce 35. En seguridad
corrige 13 e introduce 12. El acierto balanceado da igual peso a cada signo.
La diferencia de cambios es +8,0 puntos [−15,7 a +28,9]. Al retirar un actor
por vez, el cambio va de −7,2 a +2,6 en previsión y de −0,7 a +5,8 en seguridad.

La ventaja aparente en seguridad baja de 5,4 a 2,3 puntos al igualar la muestra.
El eje reciente cubre 418 parejas frente a 133 en seguridad y 523 frente a
232 en previsión. Solo el 14,2 % y el 11,8 % de las parejas nuevas, respectivamente,
admiten comparación directa. El cambio de cobertura importa al interpretar
el piloto. La comparación no identifica una transformación política ni permite
afirmar que la persistencia difiera por tema. Cada tema tiene su propia muestra.

Siguiente prueba propuesta en Chile v5: repetir el contraste con artículos
completos y evaluar si la diferencia sobrevive a retirar actores influyentes
también del entrenamiento. La ponderación actual solo varía la evaluación.

[CSV agregado](c2-matched.csv). Desde la raíz, con los datos del piloto:

```bash
export PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1
python -m scripts.c2_matched
python -m pytest -q tests/test_c2_pairs.py tests/test_c2_matched.py
```

# ¿Puede replicarse un eje inducido por el procesamiento?

El [análisis anterior](new-domains.md) encontró una bipartición al retirar
el modo global de conectividad cerebral. Aquí congelamos los lados estimados
en el grupo de descubrimiento y predecimos los signos residuales en el
grupo de validación de [BrainSpace](https://github.com/MICA-MNI/BrainSpace/blob/6ee275075f889135b7ad01379f255640d0d398b0/brainspace/datasets/base.py#L12).
Repetimos la predicción partiendo de un modelo cuyas correlaciones
poblacionales son todas no negativas.

## Resultado exploratorio

Promedio simple de ocho configuraciones (Schaefer y Vos de Wael, cada una
con 100, 200, 300 y 400 regiones). Cada fila conserva una fracción de los
pares con mayor correlación absoluta en validación.

| Pares retenidos | Negativos crudos | Negativos residuales | Acierto balanceado | Control no negativo | Lados permutados |
|---|---:|---:|---:|---:|---:|
| 5 % | 0 % | 6,4 % | 94,0 % | 90,9 % | 50,0 % |
| 10 % | 0 % | 20,7 % | 92,1 % | 90,8 % | 50,0 % |
| 20 % | 0 % | 40,4 % | 88,0 % | 87,7 % | 50,0 % |

En ambas parcelaciones de 100 regiones el modelo no negativo recupera
exactamente la misma partición que la matriz observada, salvo inversión
global. En las demás coinciden entre el 97 y el 98,5 % de las regiones.
La diferencia de acierto a favor del eje observado pasa de 3,05 puntos
al retener el 5 % a 0,23 puntos al retener el 20 %. El umbral modifica
tanto los pares seleccionados como el balance de signos.

## Diseño

1. Fijar la diagonal en uno. Retirar el primer componente de cada matriz
   por separado y reescalar a diagonal unitaria. Es una proyección
   matricial, distinta de ajustar regresiones a series de cada participante.
2. Asignar los lados por el signo del vector propio líder de la matriz
   residual completa de descubrimiento. Predecir positivo dentro de cada
   lado y negativo entre lados. La métrica promedia las tasas de acierto
   de ambas clases en validación. La selección de pares se hace por
   separado en crudo y residual. El 0 % solo describe los pares retenidos.
3. Para el control, truncar las entradas negativas de descubrimiento a
   cero antes de seleccionar el rango y ajustar el [modelo factorial](correlation-null.md).
   Usar 1.200 observaciones como supuesto para el corte de Marchenko–Pastur
   heredado del proyecto. Aplicar la misma proyección al modelo ajustado
   y predecir sobre los mismos pares residuales **observados** de validación.
4. Permutar 999 veces las etiquetas de región del eje observado conservando
   tamaños. En cada configuración ninguna permutación igualó el acierto
   observado (p unilateral con corrección de una unidad = 0,001).
   Este contraste mide correspondencia regional y rompe la geometría espacial.
   El ajuste no negativo es un control descriptivo que conserva estructura
   compartida. La diferencia entre los dos aciertos carece de prueba inferencial.

Las configuraciones reutilizan los mismos grupos. Los datos son promedios
grupales y el análisis no permite atribuir mecanismos neuronales ni evaluar
cambios individuales. La replicación de la partición es compatible con
estructura compartida de correlaciones positivas y la proyección común.
Una prueba posterior incluiría nulos espaciales y series por sujeto.

## Reproducción

Desde la raíz con las dependencias del proyecto instaladas:

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/brain_replication.py > results/brain-replication.csv
```

[Resultados por configuración](brain-replication.csv) · [Código](../scripts/brain_replication.py)

# Experimento 01 · Chile, red pública de la tesis

El eje anticipa el signo de relaciones observadas por primera vez en el
cuatrienio siguiente. La evidencia de ventaja sobre las tasas individuales
es más clara en 2018–21. El eje de 2014–17 pierde en seguridad en 2022–25.

[Protocolo previo](c2-protocol.md) · [Resultados completos](c2-public.csv)

| Entrenamiento → prueba | Tema | Evaluables / nuevas | Acierto balanceado | Referencia | Ventaja e IC descriptivo 95 % en puntos |
|---|---|---:|---:|---:|---:|
| 2014–17 → 2018–21 | Previsión | 889 / 2860 | 60,1 % | 51,4 % | +8,6 [3,5 a 13,3] |
| 2014–17 → 2018–21 | Seguridad | 188 / 617 | 64,8 % | 47,1 % | +17,8 [7,4 a 27,6] |
| 2014–17 → 2022–25 | Previsión | 232 / 1489 | 66,3 % | 53,1 % | +13,2 [4,1 a 22,1] |
| 2014–17 → 2022–25 | Seguridad | 133 / 801 | 54,6 % | 58,5 % | −4,0 [−16,7 a 8,7] |
| 2018–21 → 2022–25 | Previsión | 523 / 1489 | 61,0 % | 54,9 % | +6,0 [−0,8 a 12,7] |
| 2018–21 → 2022–25 | Seguridad | 418 / 801 | 60,0 % | 53,5 % | +6,4 [−1,0 a 13,8] |

Cinco de seis contrastes superan el criterio exploratorio (Holm 0,003,
excepto seguridad a largo plazo, 0,212). La permutación pregunta si importa
la asignación de bandos dentro de estratos. No prueba superioridad sobre
la referencia. Los intervalos de la ventaja incluyen cero en ambas pruebas
con entrenamiento 2018–21 y pueden ser demasiado estrechos por actores compartidos.

En parejas recurrentes del entrenamiento, el acierto en seguridad pasa
de 71,9 % a 64,8 % al restringir a nuevas en la primera transición y de
66,7 % a 60,0 % en la segunda. Las muestras cambian. La cobertura en nuevas
va del 15,6 % al 52,2 %. No se predice qué parejas interactuarán.
Los macrotemas públicos no garantizan separación de artículos. Falta replicar
en v5, evaluar dependencia por actor y comparar con afiliación partidaria.
Priorizar una comparación de ambos ejes sobre las mismas parejas en 2022–25.

## Reproducción desde la raíz

Con la tesis en el directorio hermano y el Parquet del manifiesto (SHA-256
75b6a8943efa39afcfea69e93ad926ca71c3815b8a91f08a66f9e5f2c437be35).

```bash
export PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1
python -m pytest -q tests/test_c2_pairs.py
python -m scripts.c2_pairs
```

Para la réplica privada, con HF_TOKEN configurado en el entorno autorizado,
ejecutar `python -m scripts.fetch_chile_v5` y `python -m scripts.c2_pairs --v5`.
El CSV identifica los bloques por su año inicial. train indica parejas de
entrenamiento y other_prior recoge otros antecedentes anteriores a la prueba.

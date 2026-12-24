# Experimento 01 · Capacidad predictiva temporal

**¿Puede una división política aprendida en el pasado anticipar acuerdos
y conflictos futuros entre actores que nunca habían interactuado entre sí
en la red observada?**

Estudiamos parejas de actores conocidos en la red pública de la tesis.
Para cada cuatrienio de prueba, buscamos parejas sin registro conjunto
desde 2014 hasta el inicio del bloque, en ningún tema ni dirección. Incluso
un empate previo cuenta como antecedente. Para 2014–17 → 2022–25 revisamos
también 2018–21. Esos años intermedios permiten descartar parejas repetidas,
pero no se utilizan para actualizar el pronóstico.

El eje queda congelado antes de la prueba y se estima sin previsión ni
seguridad. Si los actores están en el mismo bando, pronosticamos acuerdo
(+1). Si están en bandos distintos, pronosticamos conflicto (−1).
La unidad evaluada es el signo agregado de una pareja en un tema y
cuatrienio, siempre que se observe una relación con mayoría de signo.
El experimento no estima la probabilidad de que dos actores interactúen.

[Protocolo original](c2-protocol.md) · [Acierto balanceado](c2-public.csv) ·
[Precisión, recuentos e intervalos por signo](c2-precision.csv)

[Extensión 01b · Equilibrio entre precisión y sensibilidad en Chile y Birdwatch](experiments/01-precision.md)

## Precisión de los pronósticos

**De cada 100 conflictos pronosticados, ¿cuántos se observaron? ¿Y de cada
100 acuerdos?** Para responder, dividimos los aciertos de cada signo por
el número de pronósticos de ese signo. La referencia predice según las
tasas positivas históricas de ambos actores sobre las mismas parejas
evaluables. Cada modelo puede pronosticar cantidades distintas de cada signo.

| Entrenamiento → prueba | Tema | Acuerdos acertados / pronosticados | Referencia | Conflictos acertados / pronosticados | Referencia | Cobertura |
|---|---|---:|---:|---:|---:|---:|
| 2014–17 → 2018–21 | Previsión | 166/435 (38,2 %) | 30,7 % | 357/454 (78,6 %) | 71,7 % | 31,1 % |
| 2014–17 → 2018–21 | Seguridad | 25/62 (40,3 %) | 22,2 % | 106/126 (84,1 %) | 73,2 % | 30,5 % |
| 2014–17 → 2022–25 | Previsión | 55/119 (46,2 %) | 34,5 % | 93/113 (82,3 %) | 71,3 % | 15,6 % |
| 2014–17 → 2022–25 | Seguridad | 20/65 (30,8 %) | 34,4 % | 52/68 (76,5 %) | 79,2 % | 16,6 % |
| 2018–21 → 2022–25 | Previsión | 94/250 (37,6 %) | 31,6 % | 219/273 (80,2 %) | 76,8 % | 35,1 % |
| 2018–21 → 2022–25 | Seguridad | 75/198 (37,9 %) | 31,8 % | 173/220 (78,6 %) | 74,2 % | 52,2 % |

En cinco escenarios el eje mejora la precisión de ambos signos frente a
las tasas individuales. La excepción es seguridad a largo plazo. En los
seis escenarios, menos de la mitad de los acuerdos pronosticados se
observan como acuerdos. Los conflictos predominan en todos los bloques.
Por eso conviene comparar también con su frecuencia en la muestra.

### Ejemplo · Previsión en 2022–25 con el eje de 2014–17

De 1.489 parejas nuevas, 232 tenían a ambos actores clasificados en el
entrenamiento. La matriz muestra exactamente esas 232 parejas.

| Pronóstico del eje | Acuerdo observado | Conflicto observado | Total pronosticado |
|---|---:|---:|---:|
| Acuerdo | 55 | 64 | 119 |
| Conflicto | 20 | 93 | 113 |
| Total observado | 75 | 157 | 232 |

- **Precisión.** Se cumplieron 93/113 conflictos (82,3 %, intervalo
  descriptivo de 68,1 a 91,9 %) y 55/119 acuerdos (46,2 %, de 31,0 a 60,0 %).
  Los conflictos representaban el 67,7 % de las parejas evaluables y los
  acuerdos el 32,3 %.
- **Exhaustividad.** De los 157 conflictos observados, el eje detectó 93
  (59,2 %). De los 75 acuerdos observados, detectó 55 (73,3 %).
- **Acierto balanceado.** El promedio de ambas exhaustividades da 66,3 %.
  El **acierto global** fue 148/232 (63,8 %).

Pronosticar siempre conflicto habría acertado el 67,7 % de las parejas
y omitido los 75 acuerdos. Esa regla supera al eje en acierto global en
los seis escenarios, pero su acierto balanceado es 50 %. La utilidad
depende de si interesa acertar el mayor número de casos o detectar ambos
signos. No hay una única cifra de precisión para toda la red.

La precisión por signo se añadió **después del piloto** y es descriptiva.
El protocolo original conserva el acierto balanceado como medida principal.
Los intervalos de precisión usan los percentiles 2,5 y 97,5 de 1.999
réplicas con pesos exponenciales por actor (semilla 434). Cada pareja
recibe el producto de los pesos de sus actores, compartidos por ambos
modelos dentro de cada escenario. El entrenamiento queda fijo. Estos
intervalos no prueban diferencias entre modelos ni corrigen errores de
extracción. Las ventanas se solapan, por lo que no sumamos sus recuentos.

## Contraste original de acierto balanceado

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
en v5, medir la sensibilidad al retirar actores del entrenamiento y comparar
con afiliación partidaria.
El [experimento 02](c2-matched.md) compara ambos ejes sobre las mismas parejas en 2022–25.

## Reproducción desde la raíz

Con la tesis en el directorio hermano y el Parquet del manifiesto (SHA-256
75b6a8943efa39afcfea69e93ad926ca71c3815b8a91f08a66f9e5f2c437be35).

```bash
export PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1
python -m pytest -q tests/test_c2_pairs.py
python -m scripts.c2_pairs
python -m scripts.c2_pairs --precision
```

Para la réplica privada, con HF_TOKEN configurado en el entorno autorizado,
ejecutar `python -m scripts.fetch_chile_v5` y `python -m scripts.c2_pairs --v5`.
El CSV identifica los bloques por su año inicial. train indica parejas de
entrenamiento y other_prior recoge otros antecedentes anteriores a la prueba.

La opción `--precision` imprime el contenido de `c2-precision.csv` para parejas
nuevas. Admite también `--v5`. Cada fila identifica el eje (`axis`) o la
referencia (`baseline`) y el signo evaluado. `total` cuenta parejas nuevas
y `pairs` las evaluables. `correct` se divide por `predicted` para precisión
y por `observed` para exhaustividad (`recall`). `prevalence` es la frecuencia
observada del signo. `low` y `high` corresponden a la precisión. `accuracy`
es el acierto global del modelo y se repite en ambas filas. Una razón con
denominador cero queda vacía.

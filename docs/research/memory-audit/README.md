# Chile público · ¿Qué predice el eje histórico para parejas nuevas?

**En las dos transiciones consecutivas el eje alcanza 61,5 % de acierto balanceado medio.**
Las tasas históricas individuales alcanzan 51,7 % y una regla que solo considera a los
vecinos comunes alcanza 58,0 %. De las 2.018 observaciones de pareja y tema, **1.900
(94,2 %) ya tenían al menos un vecino común en el entrenamiento**. Queda abierta la
pregunta de cuánto añade el eje global al conocer la estructura local.

Es una auditoría retrospectiva del [piloto público](https://github.com/bpalas/signed-networks-cleavages/blob/1da23e32f4f6fb332dafdea739e29aa0d6368df7/docs/research/c2-public.csv).
Se reprodujeron los seis aciertos, las tasas de referencia y los recuentos de parejas
nuevas. Los controles adicionales y el promedio conjunto se eligieron después de ver
el piloto. Esta red de la tesis y [Chile v5](../chile-v5.md) pueden compartir noticias
y actores. Las dos fuentes se analizan por separado.

## Cómo se construyó la prueba

1. Reservamos pensiones y seguridad a la vez. En cada cuatrienio de origen agregamos
   el resto de los temas por pareja sin dirección, tomamos el signo de la diferencia
   entre conteos positivos y negativos y excluimos empates. Con al menos cinco vecinos
   por actor calculamos el [eje regularizado](../../../scripts/un_transfer.py) y
   descartamos posiciones indistinguibles de cero.
2. En el cuatrienio futuro contamos las parejas con signo mayoritario por tema
   (`total`). Excluimos cualquier pareja observada desde 2014 hasta el inicio de la
   evaluación en **cualquier tema**, incluidos empates y años intermedios
   (`candidates`). Ambos actores deben tener bando en el origen para puntuar (`pairs`).
   La predicción se refiere al signo de una relación ya observada en la prensa.
3. Predecimos acuerdo si coinciden los bandos. La regla de tasas predice acuerdo si
   la media de las proporciones positivas de ambos actores alcanza la de la red de
   origen. La regla local suma los productos de signos en los caminos de longitud dos
   del entrenamiento, incluidos intermediarios fuera del panel. El signo de la suma
   da el pronóstico y el empate aporta medio acierto.
4. El acierto balanceado promedia las fracciones de acuerdos y conflictos detectados.
   Siempre predecir conflicto gana en acierto bruto en las seis celdas por el exceso
   de signos negativos, con 50 % de acierto balanceado. El porcentaje de acuerdos
   pronosticados que efectivamente se observan (`ppv`) va de 30,8 % a 46,2 %.

## Resultados por celda

Los denominadores muestran la cobertura entre las parejas nuevas. El último salto
reutiliza el período de evaluación y queda fuera del promedio de las cuatro primeras filas.

| Origen → evaluación | Tema | Evaluadas / nuevas | Eje | Tasas | Vecinos | Signos que pueden cambiar | p condicional ajustada |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014–17 → 2018–21 | Pensiones | 889 / 2.860 | 60,1 % | 51,4 % | 54,6 % | 659 | 0,003 |
| 2014–17 → 2018–21 | Seguridad | 188 / 617 | 64,8 % | 47,1 % | 65,0 % | 4 | 0,640 |
| 2018–21 → 2022–25 | Pensiones | 523 / 1.489 | 61,0 % | 54,9 % | 56,9 % | 215 | 0,088 |
| 2018–21 → 2022–25 | Seguridad | 418 / 801 | 60,0 % | 53,5 % | 55,5 % | 163 | 0,068 |
| 2014–17 → 2022–25 | Pensiones | 232 / 1.489 | 66,3 % | 53,1 % | 58,1 % | 99 | 0,185 |
| 2014–17 → 2022–25 | Seguridad | 133 / 801 | 54,6 % | 58,5 % | 57,6 % | 20 | 0,640 |

- [Seis celdas](chile.csv). Permutamos los bandos 9.999 veces entre actores
  de grado y proporción positiva similares en el origen. Holm sobre seis pruebas
  deja cinco asociaciones significativas al 5 %. Este contraste evalúa la asignación
  de bandos. La comparación con los rivales requiere medir diferencias emparejadas.
  `axis_labeled` y `bloc` usan el mismo subconjunto con dos etiquetas de izquierda o
  derecha. Esas etiquetas son retrospectivas y fijas en toda la serie.
- [Vecinos](vecinos.csv). Solo 118 observaciones carecen de vecinos comunes en el
  grafo de entrenamiento. Por celda cuentan con 13, 1, 4 y 3 casos positivos.
  Ninguna de esas cuatro celdas supera la permutación tras Holm sobre ocho
  comparaciones. La precisión con tan pocos acuerdos es incierta. Para los vecinos
  se usa el grafo de origen tras quitar los temas reservados y empates. El filtro
  de parejas repetidas sí abarca el historial completo.
- [Promedios](conjunto.csv). A cada actor se le asigna un peso exponencial aleatorio
  y cada pareja recibe el producto de los dos pesos. Se usan los mismos pesos para
  todos los métodos, temas y transiciones. Con 10.000 repeticiones e igual peso por
  celda, la ventaja media es +9,7 puntos frente a tasas (percentiles 2,5 y 97,5
  de +2,4 a +16,5) y +3,5 frente a vecinos (−1,8 a +8,1). La ventaja mínima frente
  a tasas es +6,0 puntos (−8,8 a +10,3). En las seis celdas por separado, con
  5.000 repeticiones, el rango frente a tasas incluye cero. Estos rangos describen
  sensibilidad a la composición del panel con el modelo fijo. Quedan fuera el
  error de ajuste, la extracción automática y la dependencia entre noticias.

## ¿Qué ocurre al conservar los signos por actor?

En el [control condicional](controles.csv) fijamos las parejas futuras y el número
de relaciones de cada signo de cada actor. Proponemos ciclos de cuatro aristas e
invertimos sus signos si se alternan. Una trayectoria reversible de 2.000 posiciones
sitúa la observación en una posición aleatoria uniforme. La cola superior incluye
empates. Corregimos con Holm sobre las seis celdas para cada separación de la cadena.
La tabla usa cuatro propuestas por arista entre posiciones. Con dos propuestas se
mantiene la conclusión. **Solo pensiones en 2018–21 supera este control.**

La [movilidad](movilidad.csv) mide por optimización entera cuántas aristas pueden
cambiar de signo en alguna configuración que conserve los márgenes. Los cambios
pueden requerir configuraciones diferentes y la trayectoria de ciclos de cuatro
puede explorar solo algunas de ellas. Cuando hay hasta 20 signos variables,
enumeramos todas las configuraciones. En seguridad con origen en 2014 hay solo
dos y siete configuraciones, respectivamente, con p exactas sin ajuste de 0,50 y
0,429. En estos casos la prueba exacta ni siquiera puede alcanzar 0,05.

El [contraste adicional](../predictive-memory.md) compara modelos con y sin el eje sobre las mismas parejas
y con idéntica información histórica sobre vecinos, actividad y afiliación fechada.
Los agregados públicos carecen de texto e identificadores de artículo. Quedan por
evaluar la duplicación de noticias y la posible presencia de los temas reservados
dentro de «otro» en la [auditoría de v5](../corpus-audit.md).

## Reproducción

El [código](../../../scripts/memory_audit/) comprueba por SHA-256 los dos archivos de
la [tesis pública en la revisión 2740211](https://github.com/bpalas/signed-cleavage-chile/tree/2740211),
`data/mart/signed_network.parquet` y `results/actor_coalitions.csv`. Busca ese repositorio
junto a este o acepta `--thesis RUTA`. Desde la raíz de `signed-networks-cleavages`,
con las dependencias del proyecto y el extra de desarrollo para las pruebas, ejecutar

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.memory_audit
OPENBLAS_NUM_THREADS=1 python -m pytest tests/test_memory_audit.py
```

Se escriben los cinco CSV agregados en esta carpeta. Usar `--output RUTA` para
comparar una nueva ejecución sin sobrescribirlos. La prueba de integración se omite
si falta la copia hermana de la tesis.

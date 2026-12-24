# Experimentos · Chile y comparación internacional

Los estudios son exploratorios. Los cuatro primeros usan la red pública de la tesis. El quinto incorpora la ONU, el Parlamento Europeo y redes sintéticas.
La réplica completa con temas abiertos y validados de Chile v5 sigue pendiente.

| Experimento | Pregunta | Hallazgo | Datos |
|---|---|---|---|
| [01 · Predicción temporal](../c2-pilot.md) | ¿Se anticipa el signo de parejas nuevas? | El eje supera en promedio al control individual en cinco de seis escenarios. Tres intervalos excluyen cero. | [CSV](../c2-public.csv) |
| [02 · Parejas comunes](../c2-matched.md) | ¿Mejora el eje más reciente? | Cubre más parejas, sin ventaja robusta en las mismas parejas. | [CSV](../c2-matched.csv) |
| [03 · Transferencia temática](03.md) | ¿Los temas comparten una división? | El acierto supera la media aleatorizada en los tres bloques. Sigue abierta la posibilidad de varios ejes. | [Figura](03-transfer.png) · [CSV](03-summary.csv) |
| [04 · Actores elegibles fijos](04.md) | ¿Se sostiene la transferencia con el mismo panel por origen? | Cuatro cruces son comparables. Hay señal en los dos últimos bloques, sin evidencia concluyente de un máximo temporal. | [CSV](04-summary.csv) · [Calidad](04-quality.md) · [Simulaciones](04-noise.md) |
| [05 · Temas y comunidades con neutrales](05/README.md) | ¿Separar por temas mejora el pronóstico? | La red global supera en promedio a la variante temática seleccionada en ambas pruebas temporales. | [Temas](05/summary.csv) · [Comunidades](05/communities.csv) |

## Qué falta para sostener las conclusiones

1. **Comparar con las coaliciones** ([B10](https://github.com/bpalas/signed-networks-cleavages/issues/39)).
   Evaluar el eje y un pronóstico por coalición contemporánea en las mismas
   parejas, incluido el subconjunto sin historial conjunto.
2. **Validar los temas de Chile v5.** Revisar la [auditoría existente](https://github.com/bpalas/signed-networks-cleavages/pull/40),
   decidir la [fuente temática](https://github.com/bpalas/signed-networks-cleavages/issues/38)
   y completar las [dos lecturas independientes](https://github.com/bpalas/signed-networks-cleavages/issues/23).
   Congelar las capas antes de [probar transferencia](https://github.com/bpalas/signed-networks-cleavages/issues/31)
   y [persistencia](https://github.com/bpalas/signed-networks-cleavages/issues/32).
3. **Separar realineamiento de error de estimación.** Contrastar el
   [piloto temporal](https://github.com/bpalas/signed-networks-cleavages/pull/12)
   y las calibraciones [por semanas](https://github.com/bpalas/signed-networks-cleavages/pull/41)
   y [con bandos fijos](https://github.com/bpalas/signed-networks-cleavages/pull/43).
   Medir falsos positivos antes de buscar fechas de cambio en el panel observado.
4. **Replicar fuera de la muestra.** Comparar temas descubiertos, particiones
   aleatorias de igual tamaño y un modelo que combine redes globales y temáticas.
   Reservar nuevos periodos para la [validación externa](https://github.com/bpalas/signed-networks-cleavages/issues/33).

Las PR enlazadas son trabajos relacionados. Sus resultados no se incluyen en
los CSV de este registro. Registrar antes de cada prueba la muestra, la
métrica y el control. Conservar los resultados negativos y distinguir los
análisis previstos de las exploraciones posteriores.

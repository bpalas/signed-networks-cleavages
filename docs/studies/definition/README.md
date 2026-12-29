# Estudio 14 · ¿La medida reconoce una división compartida?

**Regla escrita antes de la evaluación.** La medida se desarrolló con simulaciones de otras semillas. La evaluación usa simulaciones nuevas sobre la participación y los márgenes de la Corte (2 cortes) y la ONU (4 cortes).

- **Fuerza presente** si $p\le0{,}05$ frente a 39 tablas con los mismos márgenes por tema y período.
- **Misma división** si ambas fuerzas están presentes y el parecido es al menos 0,5. **Distinta** si es menor. **Indeterminado** en otro caso.

Se compara cada pareja de temas, cada tema con el resto y cada período con el siguiente. La historia reúne los períodos previo y de origen.

| Criterio, por sistema y tipo de comparación | Límite |
|---|---:|
| Fuerza declarada cuando no hay división | 10 % como máximo |
| Entre decisiones sobre divisiones distintas, llamadas «misma» | 10 % como máximo |
| Entre decisiones sobre la misma división, llamadas «misma» | 90 % como mínimo |

La **cobertura**, proporción de comparaciones decididas, se informa sin límite. El umbral 0,5 deja fuera el cambio de peso 80/20, cuyo parecido teórico es 0,47.

---

# Resultado

**En la Corte la medida reconoce la división entre temas y entre períodos. En la ONU solo entre períodos.** Las cifras juntan todas las simulaciones con respuesta conocida.

| Sistema | Comparación | Misma división, llamada «misma» | Distinta, llamada «misma» | Fuerza falsa | Cobertura, misma / distinta |
|---|---|---:|---:|---:|---:|
| Corte | Temas entre sí | 98 % | 2 % | 3 % | 45 % / 44 % |
| Corte | Tema y resto | 99 % | 2 % | 4 % | 63 % / 48 % |
| Corte | Períodos | 100 % | 6 % | **10,2 %** | 86 % / 100 % |
| ONU | Temas entre sí | **67 %** | 0 % | 3 % | 3 % / 1 % |
| ONU | Tema y resto | **75 %** | 10 % | 5 % | 15 % / 5 % |
| ONU | Períodos | 99 % | 0 % | 3 % | 79 % / 16 % |

En negrita, lo que incumple un límite. Son 16 réplicas por caso en la Corte y 8 en la ONU, donde solo se simularon los casos sin división, estable, fragmentado y giro.

- **El 10,2 % de la Corte supera el límite de 10 %.** Se midió otra vez, después de verlo, con 500 simulaciones y otra semilla: 5,1 % (error estándar 0,6 %), igual al nivel nominal. La lectura es variación de la muestra. En esas simulaciones la fuerza apareció en ambos períodos a la vez en menos del 1 %.
- **Cambio de peso.** En la Corte, el 12 % de los cambios 80/20 se llama «misma división». Su parecido mediano es 0,33 y 0,29, por debajo del 0,47 teórico.
- **Pocos votos inflan el parecido.** Con la misma división la mediana va de 1,0 a 1,4. Usarlo para decidir, no como porcentaje.
- **En la ONU casi no hay decisiones entre temas.** Las pocas que hay se equivocan un tercio de las veces cuando la división es la misma. No se interpreta la transversalidad de sus votos reales.

## Votos reales ya explorados

Descriptivo. Cada cálculo se repitió tres veces con otras tablas de comparación. [Corte](real-scotus.csv) y [ONU](real-un.csv).

- **Corte, historia hasta 1999.** Las 15 parejas de temas dan «misma división» en las tres repeticiones.
- **Corte, historia hasta 2011.** Se decide el 56 % de las comparaciones y todas dan «misma». El área judicial queda indeterminada con todas las demás, salvo una repetición con derechos civiles.
- **Entre períodos.** «Misma división» en todos los cortes de la Corte y la ONU.

## Qué cambió frente al primer intento

El primer intento (commit `c591320`) partía cada tabla en mitades y juntaba temas en una sola tabla. Eso último confundía una tendencia que varía por tema con una división. Ahora cada tema y período conserva sus propios márgenes, el peso de cada pareja depende de cuánto puede moverse, y la tabla observada ocupa un lugar al azar en la cadena de comparación, lo que hace exacto el valor p de la fuerza aunque la cadena se mezcle despacio.

## Límites

Dos bandos, decisiones independientes y divisiones casi ortogonales. Faltan tres bandos, solapes intermedios y votaciones encadenadas. Europa no se evaluó.

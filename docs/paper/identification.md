# Estudio 13 · ¿Cuándo se puede identificar una división compartida?

**Protocolo escrito antes de calcular.** Responde al [siguiente control](claims.md) de la especificación. Los datos solo aportan quién votó, cuántos votos suma cada persona y cómo se reparte cada decisión. Las divisiones se plantan, así que la respuesta correcta se conoce. No se abre ninguna reserva.

## Qué se simula

En cada tabla de tema y período se conservan la participación, el total de cada persona y el reparto de cada decisión. Dentro de esos límites se sortean votos con probabilidad proporcional a

$$
\prod_e \cosh\Big(\tfrac{\theta}{4}\sum_i u_{ei}x_{ie}\Big),
$$

donde $x_{ie}=\pm1$ es el voto y $u_{ei}=\pm1$ el bando que rige en la decisión $e$. Sin contar los márgenes, $\theta$ es la diferencia entre bandos en la escala logit, con la dirección de cada decisión al azar. Con $\theta=0$ todas las tablas compatibles son igual de probables. Esa es la hipótesis nula de los pilotos [11](pilot.md) y [12](un-pilot.md).

| Escenario | Historia | Dos destinos | Respuesta correcta para un par |
|---|---|---|---|
| Solo tendencias | $\theta=0$ | $\theta=0$ | No transfiere |
| Eje estable | bandos $u$ | bandos $u$ | Transfiere |
| Giro | $u$ | bandos $w$ | No transfiere |
| Mixto | $u$ | tres temas al azar siguen $u$ y tres siguen $w$ | Solo si ambos siguen $u$ |
| Cambio de peso | cada decisión sigue $u$ (80 %) o $w$ (20 %) | $u$ (20 %) o $w$ (80 %) | Nadie cambió de bando. Se informa aparte |

$u$ es la división estimada con los seis temas en el período de origen real. $w$ es la misma división con las personas permutadas, exigiendo un coseno al cuadrado con $u$ de 0,05 o menos.

## Sistemas

| Sistema | Cortes | Destinos |
|---|---|---|
| Corte Suprema | Los dos del piloto 11 | Seis áreas, 30 pares |
| ONU | Los cuatro del piloto 12, solo primeras apariciones | Seis temas, 60 pares |
| Parlamento Europeo | Previa 2019–20, 2020–21 y 2021–22. Origen 2021, 2022 y 2023. Prueba 2022, 2023 y 2024 | Códigos OEIL 2, 3, 4, 6, 7 y 8, 45 pares. Primera votación de cada procedimiento |

El panel de cada corte son las personas con voto en los seis temas de ambos períodos históricos. En los pilotos dependía de los cuatro temas de cada ajuste. Se comprobará en la Corte y la ONU cuánto cambia eso los resultados reales. **En Europa no se calcula la transferencia real**, para no gastar la réplica.

## Regla que se evalúa

Es la de los pilotos, sin cambios. Eje de cuatro temas, trayectoria de márgenes fijos en cada destino, el mayor de los dos p, Holm sobre todos los pares del sistema, 5 % y exceso positivo en ambos. Una tabla inmóvil recibe p = 1. Se usan 1.500 posiciones, y 1.000 en Europa.

- **Falsos positivos.** Proporción de réplicas con al menos un par declarado por error. Máximo aceptable, 10 %.
- **Potencia.** Proporción media de pares verdaderos que se declaran. Mínimo aceptable, 80 %.
- También se informan las dos sin corregir por Holm, el error Monte Carlo y los destinos inmóviles.

$\theta$ vale 1, 2 y 4 en el eje estable y en el giro, y 2 en los otros dos. Se hacen 100 réplicas por condición, y 60 en Europa. Las conclusiones por sistema son **identificable** si cumple ambos límites con algún $\theta$, y **no identificable** si no los cumple con ninguno.

## Segunda pregunta · Giro o cambio de peso

Con los seis destinos ya revelados se estima su eje común y se compara con la historia de dos maneras. La memoria del eje principal, y la parte que queda dentro del espacio de los dos primeros ejes históricos. Se mide con el AUC si cada una distingue un giro de un cambio de peso. Es descriptivo.

## Qué no responde

La potencia es condicional a los márgenes observados. Si la división real también produjo esos márgenes, esa parte de la señal queda fuera del contraste. El modelo supone que los votos son independientes dados los bandos y los márgenes. Bloques más finos, líneas de partido o votaciones encadenadas pueden cambiar las cifras.

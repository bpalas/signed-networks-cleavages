# C2 · ¿Persiste la división o persisten los bandos?

## Diseño previo a la auditoría

Separar **transferencia** (el eje de otras capas predice el signo de las
relaciones reservadas) y **continuidad** (el eje y los bandos conservan sus
posiciones relativas en los mismos actores). Para un tema y ventana usamos
la diferencia de acierto balanceado respecto del nulo de márgenes fijos
[ya calculado](margins.md). Informamos la fracción de ventanas con ventaja
positiva y evidencia tras Holm, sin tratar ventanas como réplicas independientes.
Medimos por separado continuidad del eje con la correlación absoluta de sus
coordenadas y continuidad de los bandos con la correlación absoluta de sus
signos. En ambos casos se admite una orientación global opuesta.

- ONU, 1995–2019. Retomar la observación exploratoria sobre derechos humanos.
  Congelar la intersección de los paneles elegibles de los cinco quinquenios.
  Reestimar sin derechos humanos. Comparar ponderación original y peso total
  unitario por título normalizado dentro de cada tema y ventana. Mantener
  faltantes como títulos individuales. Retirar cada año por separado, sin
  alterar el panel, para medir sensibilidad de las transiciones. Comparar
  también contra la omisión de cada tema de entrada.
- Simulación. Separar rotación gradual y quiebre de cambios de precisión con
  dos bandos balanceados. Comparar con bandos conocidos y calibrar el mínimo
  de continuidad de toda la trayectoria con paneles estables independientes.
- Comparación financiera exploratoria. Usar las mismas cinco ventanas y las
  49 carteras industriales de Kenneth French. Comparar dos ponderaciones
  de los mismos activos en meses disjuntos, con y sin retirar el primer
  componente. Es una prueba de sensibilidad al procesamiento. Las dos
  construcciones no representan temas independientes ni antagonismo político.

## La ONU obliga a revisar la interpretación de los bandos

Hay evidencia de que la división estimada con otros temas sigue anticipando
derechos humanos. La aparente rotación inicial de bandos es mucho más sensible
a la definición de grupo de lo que sugería el [primer análisis](margins.md).

![Continuidad de la posición y tamaño de la minoría en la ONU](axis-audit.png)

Para el tema reservado $h$ y el período $t$, usamos los otros cinco temas
para obtener el primer vector propio $u_{-h,t}$ del promedio de proyectores,
sin acoplar períodos. Sean $z_t$ sus signos y $B_t$ el acierto balanceado
en el tema excluido. Distinguimos tres cantidades en el panel común.

$$
G_t = B_t - E_0[B_t],\qquad
C_t = |\mathrm{corr}(u_{-h,t-1},u_{-h,t})|,\qquad
S_t = |\mathrm{corr}(z_{t-1},z_t)|.
$$

El nulo de G conserva márgenes por país y resolución y la máscara de
participación. Su esperanza se aproxima con el [contraste reversible](margins.md).
C mide la continuidad de posiciones relativas, S la de una bipartición
con corte en cero. Si una etiqueta es constante, S queda indefinida.
Un desplazamiento común de las posiciones conserva C y puede cambiar S.
Por eso registramos también rangos, tamaño del grupo menor y sensibilidad
al excluir capas. La correlación por rangos y la exclusión de cuatro actores
se incorporaron tras ver el resultado inicial.

| Transición entre inicios de quinquenios | C | Rangos | S | Grupo menor | Rango de C al retirar años |
|---|---:|---:|---:|---:|---:|
| 1995 → 2000 | 0,895 | 0,869 | 0,306 | 33 → 4 | 0,862–0,957 |
| 2000 → 2005 | 0,904 | 0,843 | 0,300 | 4 → 34 | 0,885–0,914 |
| 2005 → 2010 | 0,941 | 0,868 | 0,901 | 34 → 29 | 0,783–0,947 |
| 2010 → 2015 | 0,947 | 0,874 | 0,938 | 29 → 32 | 0,805–0,959 |

Los 131 países cumplen los criterios de participación en los cinco temas de
entrada en todas las ventanas. Esto selecciona países persistentes y usa
cobertura futura. Es una auditoría retrospectiva. Cada rango cubre las 25
combinaciones de retirar un año de cada ventana y reestimar, sin interpretación
de intervalo de confianza. Al retirar del cálculo de correlación los cuatro
miembros del grupo pequeño de 2000–2004 sin volver a ajustar los ejes,
las dos primeras C son 0,945 y 0,942. S queda indefinida en ambas.
Al retirar colonialismo y reestimar, S supera 0,95 en las primeras dos
transiciones. Al retirar desarme queda en 0,28 y 0,31. Las etiquetas son
sensibles a qué temas se usan para inferirlas.

### Transferencia con panel fijo

En el análisis adicional se usa una votación por unidad de peso o una unidad
por título normalizado dentro de cada tema y quinquenio, tanto en las redes
de entrada como en la puntuación de derechos humanos. Normalizamos mayúsculas
y puntuación y quitamos el sufijo a partir de «: resolution». Cada título
faltante se conserva por separado. Títulos amplios pueden unir resoluciones
distintas y cambios de redacción pueden separar una familia. Las repeticiones
entre períodos aún pueden generar dependencia.

| Quinquenio | Votaciones | Grupos de título | G por voto (pp) | G por título (pp) |
|---|---:|---:|---:|---:|
| 1995–1999 | 39 | 13 | +16,1 | +18,8 |
| 2000–2004 | 47 | 28 | +6,7 | +9,0 |
| 2005–2009 | 63 | 40 | +15,7 | +14,0 |
| 2010–2014 | 54 | 21 | +7,9 | +3,4 |
| 2015–2019 | 63 | 34 | +12,8 | +10,9 |

En ambas ponderaciones G es positivo y supera el control en 5/5 ventanas.
El mayor p de Holm sobre las diez comparaciones es 0,02125 en 2010–2014,
cuando faltan 11 títulos. En 2015–2019 faltan 13. El tema se seleccionó
por los resultados previos. La corrección cubre esta sensibilidad y no
convierte las ventanas reutilizadas en evidencia confirmatoria independiente.

## Simulación de errores de interpretación

Cada trayectoria tiene 40 actores, seis períodos y tres capas completas con
los mismos bandos. Cada signo se invierte de forma independiente con probabilidad
0,35 o 0,45 durante un período débil. Se estima un eje regularizado sobre la
suma de adyacencias. El cambio gradual intercambia dos actores de cada lado
en cada paso y el abrupto intercambia diez de cada lado al entrar al cuarto
período. La reversión cambia los bandos en los períodos 3 y 4 y luego los restaura.

Calibramos cada regla con el percentil 5 inferior de su mínimo en 300 trayectorias
estables. Hay alerta si el mínimo es estrictamente menor. La regla adyacente usa
las cinco transiciones. La confirmada toma el máximo entre la continuidad del
par interior y la de sus dos vecinos exteriores y busca el mínimo entre las
tres posiciones posibles. La de extremos exige discordancia tanto entre 1 y 6
como entre 2 y 5. Las dos últimas reglas son exploratorias, añadidas después
del primer ensayo. El cuadro usa semillas nuevas, 300 por escenario, con los
mismos sorteos entre escenarios. Porcentaje de trayectorias con alerta binaria.

| Escenario | Adyacentes | Confirmación | Extremos |
|---|---:|---:|---:|
| Estable | 3,7 % | 0,7 % | 0 % |
| Rotación gradual | 100 % | 100 % | 100 % |
| Quiebre central | 100 % | 100 % | 100 % |
| Estable, débil en 4 | 100 % | 9,3 % | 0 % |
| Estable, débil en 3 y 4 | 100 % | 100 % | 0 % |
| Quiebre, débil en 3 y 4 | 100 % | 100 % | 100 % |
| Estable, débil en 5 y 6 | 100 % | 100 % | 100 % |
| Reversión | 100 % | 100 % | 0 % |

Las reglas adyacente y confirmada localizan los 300 quiebres centrales con
ruido ordinario. Los extremos pierden la reversión y no localizan fechas.
Probamos dejar indeterminada la trayectoria si el mínimo temporal del producto
medio de signos de una misma arista entre capas queda por debajo del percentil
1 de calibración. Esto deja indeterminados 289/300 paneles con dos períodos
centrales débiles, tanto con quiebre como sin él. Las 11 alertas confirmadas
restantes son idénticas en frecuencia. El filtro conserva poca información en
este régimen. No trasladamos umbrales de grafos completos a votos reales.

## Control financiero

Se usó una [copia archivada de FF49](https://github.com/we72028-jpg/rcse-residual-spectral-entropy-replication/tree/645c8791211d63d1d5123a8ebc849ab74c133537/results_final/raw)
con verificación SHA-256, porque el sitio de Dartmouth bloqueó la descarga.
La cabecera declara CRSP 202603. Hay 6.294 días completos entre 1995 y 2019.
Estimamos el eje de correlaciones de carteras ponderadas por valor en meses
pares y predecimos el signo de las correlaciones de carteras equiponderadas
en meses impares. Intercambiamos las paridades y retiramos por separado el
primer componente en cada muestra. Los pares tienen peso igual dentro de cada
signo. No se interpreta como validación de clivajes sociales.

- Con retornos brutos, el grupo menor tiene cero o una industria en las diez
  evaluaciones. Cuatro redes de prueba no tienen correlaciones negativas.
  Un acierto elevado en las otras puede depender de poquísimas aristas.
- Con residuos, entre 2000–2004 y 2005–2009, C cae a 0,164 y 0,120 según
  la paridad. En 2005–2009 las estimaciones entre ponderaciones y meses
  disjuntos presentan correlaciones absolutas de 0,893 y 0,910 y aciertos
  de 76,7 % y 75,4 %. Hay reproducibilidad dentro de la ventana junto con
  baja continuidad desde la anterior. Es una observación exploratoria con
  activos compartidos. Falta descartar intercambio de modos espectrales,
  efectos del procesamiento y sensibilidad a la ventana.

## Reproducción

[Panel fijo](axis-audit.csv) · [Transferencia](axis-transfer.csv) ·
[Simulaciones](rotation.csv) · [Industrias](industry-persistence.csv)

Desde la raíz, con el paquete instalado y Matplotlib para la figura.

```bash
export OPENBLAS_NUM_THREADS=1
python -m scripts.continuity_audit > docs/research/axis-audit.csv
python -m scripts.continuity_audit --heldout > docs/research/axis-transfer.csv
python -m scripts.continuity_audit --simulate > docs/research/rotation.csv
python -m scripts.industry_persistence > docs/research/industry-persistence.csv
python -m scripts.plot_continuity
```

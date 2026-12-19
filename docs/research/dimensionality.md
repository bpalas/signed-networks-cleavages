# ¿Cuándo se reduce la dimensión del conflicto?

**Hipótesis H1.** Con intensidad de antagonismo por capa comparable, los
conflictos pueden pasar de dividir a los actores de varias maneras a hacerlo
sobre un eje común. Si esa concentración es sustantiva, el eje estimado
debería anticipar mejor las relaciones de un tema excluido. Si además
persiste, debería transferirse a la ventana siguiente.

El término *colapso dimensional* queda reservado para una reducción sostenida
hacia una dimensión. Un descenso puntual cuenta como evidencia exploratoria.
Para clasificar un clivaje seguimos evaluando por separado el antagonismo,
la alineación, la persistencia y el anclaje externo de [DF4](../df4.md).

## Medición con actores comparables

En cada tema y periodo construir una adyacencia simétrica con signo $A$.
Sea $D$ la diagonal de grados absolutos. Sobre actores activos estimar el
vector propio de mayor valor algebraico de $D^{-1/2}AD^{-1/2}$ y obtener
posiciones $x=D^{-1/2}v$. Conservar el salto entre los dos mayores valores
propios y evaluar estabilidad al dividir las observaciones. Un eje casi
degenerado puede rotar por ruido. Comparar también el subespacio de dos
dimensiones en ese caso.

Para un panel fijo de $n$ actores y $L$ temas, centrar y normalizar cada
vector de posiciones en ese panel. Excluir del análisis principal las
ventanas con vectores constantes, ejes inestables o panel insuficiente según
criterios calibrados en simulación. Registrar todas las exclusiones.
Con $u_{\ell t}$ unitario y pesos iguales por tema, calcular

$$
Q_t=\frac{1}{L}\sum_{\ell=1}^{L}u_{\ell t}u_{\ell t}^{\top},
\qquad a_t=\lambda_{\max}(Q_t),
\qquad d_t=\frac{1}{\operatorname{tr}(Q_t^2)}.
$$

El proyector elimina la ambigüedad de signo. La traza de $Q_t$ es uno y
$1\le d_t\le\min(L,n-1)$. Si $U$ contiene los ejes como columnas, basta
diagonalizar $U^\top U/L$. Aquí $d_t$ mide la diversidad **entre temas**.
La [tesis](https://github.com/bpalas/signed-cleavage-chile/blob/2740211/src/signed_cleavage/metrics/alignment.py)
usa entropía espectral de una adyacencia para medir dimensión dentro de un grafo.

Una identidad permite interpretar el resultado. Si $\bar r_t^2$ denota el
promedio de las correlaciones **al cuadrado** sobre pares distintos de temas,

$$
\operatorname{tr}(Q_t^2)
= L^{-2}\sum_{\ell,m}(u_{\ell t}^{\top}u_{mt})^2
=\frac{1+(L-1)\bar r_t^2}{L}.
$$

Por tanto, la correlación cuadrática media y la dimensión son dos maneras
de resumir la misma información. La validación independiente proviene de
las relaciones excluidas. Comparar $a_t$ y $d_t$ con el peso de cada tema
fijo para evitar que el crecimiento de una sola capa simule convergencia.

## Predicciones que separan mecanismos

En el [simulador](../../scripts/simulate_multiplex.py), para los ejes
plantados sin error de estimación, dos temas que comparten eje y un tercero
ortogonal producen autovalores 2/3 y 1/3. La dimensión es 1,8. Al alinear
los tres, baja a 1. En cambio, si los tres rotan juntos hacia el eje
ortogonal, la dimensión permanece en 1. Ese realineamiento se detecta con
$1-(w_t^\top w_{t-1})^2$, donde $w_t$ es el eje principal de $Q_t$ en el
mismo panel y tiene brecha espectral suficiente.

1. **Simulación.** Invertir la secuencia del escenario `crosscut` para
   estudiar convergencia. Variar progresivamente la fracción de actores
   que cambia en C. Mantener pares y errores apareados entre escenarios.
   Medir también antagonismo y proporción negativa realizados. Usar
   `stable`, `realignment` y `noise` como controles. Repetir con la
   cobertura de Chile para cuantificar falsas detecciones.
2. **Transferencia.** Para cada tema, retirarlo antes de estimar el eje y
   ajustar parámetros. Predecir signos de pares por el producto de lados
   respecto de la media. Comparar acierto balanceado y cobertura con la
   historia del propio tema. Evaluar por separado pares nuevos. Impedir que
   el mismo evento aparezca en entrenamiento y prueba. Si los datos
   agregados impiden reconocerlo, declarar esa limitación.
3. **Tiempo.** Comparar ejes independientes, supra-Laplaciana temporal
   y seguimiento de subespacios ante saltos y cambios graduales. Usar
   únicamente datos disponibles hasta el corte para pronosticar. Reservar
   el ajuste con periodos futuros para reconstrucción retrospectiva.
   Comparar SiGAT sobre los mismos actores y aristas, documentando si
   intervienen etiquetas partidarias para orientar su representación.
4. **Criterio de revisión.** Si el descenso de dimensión se reproduce al
   permutar identidades por estratos de actividad entre temas, o desaparece
   al fijar la cobertura, revisar la explicación por composición. Aplicar
   una permutación por tema constante en el tiempo para conservar sus
   trayectorias cuando el panel sea fijo. Si cae la dimensión sin mejorar
   la transferencia, queda sin apoyo la predicción principal de H1.

## Viabilidad en las noticias de Chile

Datos de [la tesis, versión 2740211](https://github.com/bpalas/signed-cleavage-chile/tree/2740211/data/mart).
Se excluyen `otro` y `no_politico`. Se exige más de 60 % de interacciones
con el mismo signo por par y tema, recalculado en cada ventana. El grado
mínimo es por tema. Se incluyen las ventanas parciales de 2026.

| Ventana | Grado mínimo | Ventanas sin actores en los 15 temas | Mediana de actores comunes por par de temas | Pares con ≥20 actores comunes |
|---|---:|---:|---:|---:|
| Semestre | 1 | 14/25 | 14 | 1.010/2.625 |
| Semestre | 3 | 19/25 | 2 | 109/2.625 |
| Año | 1 | 4/13 | 32 | 969/1.365 |
| Año | 3 | 5/13 | 6 | 213/1.365 |

El corte de 20 ilustra cobertura. Para el primer piloto, seleccionar por
cobertura en años de entrenamiento un subconjunto fijo de temas y actores.
Comparar con ventanas semestrales y publicar la pérdida de cobertura.
Conservar los 15 temas para la evaluación por tema excluido cuando sea viable.
Correlaciones calculadas con actores distintos para cada par pueden formar
una matriz indefinida. Evitar interpretarla como el Gram de un panel común.

Desde la raíz, con ambos repositorios en directorios hermanos:

```bash
.venv/bin/python scripts/topic_overlap.py ../signed-cleavage-chile/data/mart/signed_network.parquet > results/topic-overlap.csv
```

Cada fila representa un par de temas por ventana y umbral. Para contar
ventanas, tomar una sola vez la columna `all` por periodo y grado.
La columna `pair` cuenta actores comunes en ambas capas.

[Resultados del piloto](pilot.md) · [Antecedentes](prior-art.md) · [Roadmap](../roadmap.md)

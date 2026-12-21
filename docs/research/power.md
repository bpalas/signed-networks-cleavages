# ¿Detectamos un segundo eje si sabemos que existe?

Adaptación del [experimento de potencia de la tesis](https://github.com/bpalas/signed-cleavage-chile/blob/2740211/scripts/analysis_kappa_power.py)
a las cinco ternas de [Chile 2020–2021](pilot.md). Cada terna conserva
su panel de actores con grado al menos tres en las seis capas. Cada año
se calibra por separado. El contraste estudia la resolución del detector
dentro de cada año. La diferencia temporal requiere otro contraste.

## Resultado del piloto

Promedios simples sobre 5 ternas × 2 años × 3 elecciones del tema que
cambia. Las falsas alarmas se promedian sobre los 10 paneles anuales.

| Método | Potencia media | Falsas alarmas | Casos con potencia ≥80 % |
|---|---:|---:|---:|
| Razón espectral agregada | 61,2 % | 4,5 % | 10/30 |
| Dimensión estándar | 7,2 % | 4,4 % | 0/30 |
| Dimensión regularizada | 71,9 % | 5,0 % | 20/30 |

La regularización da mayor potencia que la agregación en 19 de las 30
comparaciones. Su media pasa de 54,3 % en 2020 a 89,4 % en 2021.
Para un cambio localizado en campaña electoral pasa de 11,7 % a 95,3 %.
La capacidad de detectar la misma alternativa depende de la red observada.

| Dimensión regularizada media | 2020 | 2021 | Cambio |
|---|---:|---:|---:|
| Observada | 2,306 | 1,755 | −0,551 |
| Un eje más ruido | 1,994 | 1,614 | −0,380 |
| Observada menos referencia | 0,312 | 0,141 | −0,172 |

Las diferencias se calculan antes de redondear. La referencia también cae
porque topología y ruido estimado varían entre años. El contraste temporal
pendiente debe conservar la dependencia de actores y parejas entre años y
reestimar los parámetros en cada réplica. Usar el regularizado como candidato
principal y la razón agregada como comparación en una validación nueva.
Una segunda dimensión repartida entre todos los temas requerirá otra
simulación antes de generalizar la ventaja encontrada.

## Diseño

1. Sumar las adyacencias signadas de los tres temas (un voto por par y
   tema, con cancelación de empates). Estimar los lados por el signo del
   primer vector propio algebraico de la suma. En cada tema estimar la
   tasa de error como la proporción de relaciones incompatibles con esos lados.
2. Conservar todas las parejas observadas por capa. En cada arista generar
   el producto de los lados e invertirlo independientemente con la
   probabilidad estimada para su tema. Este modelo conserva densidad y
   actividad, y permite que varíe la fracción de signos negativos.
3. Generar 199 réplicas de referencia por terna y año. Calcular en cada
   una la razón de los dos mayores autovalores de la suma (1 menos la
   kappa de la tesis, con numerador truncado en cero) y la dimensión
   temática con ambas normalizaciones. Para los tres estadísticos valores
   altos favorecen más de un eje. Usar la cola superior con corrección de
   una unidad y nivel nominal de 5 %.
4. Usar 100 réplicas nuevas para medir falsas alarmas. En cada una hacer
   que un tema por turno siga una segunda bipartición independiente,
   manteniendo las mismas inversiones de signo. El eje alternativo cambia
   cada lado con probabilidad 1/2. La potencia es la proporción de rechazos
   para cada tema cambiado. Es una alternativa fuerte y localizada en una
   capa completa. En la tesis el segundo eje afectaba aristas al azar.
5. Para cada cambio, la matriz de esa capa pasa de A a SAS, con S diagonal
   de signos. Los grados absolutos se conservan, por lo que los vectores
   propios normalizados se transforman por S. Volvemos a centrar las
   posiciones en el panel y recalculamos la dimensión. Para la suma se
   vuelve a resolver el problema espectral. El test de regresión contrasta
   esta transformación con el ajuste completo.

## Reproducción

Primero exportar las redes del [piloto](pilot.md#reproducir-desde-la-raíz).
Desde la raíz del proyecto:

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/topic_power.py data/processed/chile_panels/chile-2020-*.edges.arrow > results/topic-power.csv
```

[Resultados por terna, año, método y tema](topic-power.csv). La potencia
varía con el tema. Los demás estadísticos de cada método se repiten en
las tres filas de la misma terna y año, salvo la tasa de error de la capa.
El campo `p_model` es descriptivo porque eje y ruido se ajustan con los datos
analizados. Las ternas comparten actores y temas. Con 100 ensayos, el error
estándar Monte Carlo de una potencia condicional puede llegar a 5 puntos,
sin contar la variación del umbral de calibración.

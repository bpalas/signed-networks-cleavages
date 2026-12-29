# ¿Cuánto se alinean las secciones de DerStandard con los bandos de las demás?

Ensayo exploratorio del 28 de diciembre de 2026. Parte de
[Fraxanet et al. (2024)](https://doi.org/10.1093/pnasnexus/pgae276) y usa los votos
públicos del foro, ya explorados en otros experimentos.

**Alcance.** Esta comparación retrospectiva mide alineación entre secciones
en un panel de participantes recurrentes. La selección del panel y de las
secciones usa el período completo. El estudio aporta evidencia descriptiva
sobre transversalidad. Queda fuera de las pruebas de pronóstico G3 y G4 del
[artículo](../paper/claims.md).

## Protocolo escrito antes de calcular

**Qué hacen ellos.** Estiman dos grupos con toda la red de 2014 a 2021 y miden en cada
tema el índice SAI, la baja de la frustración frente a barajar los signos. El tema
evaluado parece participar en la estimación de los grupos. No vimos un control que lo
excluya. Dejan para después seguir la calidad de la partición en el tiempo.

**Datos.** Votos entre personas registradas como votantes en los archivos de
cada año de 2014 a 2021. La primera etiqueta del artículo determina la sección.
Se evalúan secciones con al menos 200.000 votos en todo el panel. Las secciones
más pequeñas también contribuyen a estimar los bandos.

**Grupos.** Un vínculo por pareja con al menos tres votos. Es positivo si la media de
Beta(1 + positivos, 2 + negativos) pasa de 0,6 y negativo si baja de 0,4. Se buscan
dos grupos de baja frustración mediante búsqueda local desde el eje espectral y
5 inicios al azar. Es una aproximación a su método.

| Medida por tema | Pregunta |
|---|---|
| SAI con el tema | La versión de ellos |
| SAI sin el tema | ¿Se alinea con la línea que forman los demás? (Align, Cl2) |
| SAI con control de volumen | Retira al azar un volumen esperado de votos igual al del tema |
| SAI entre períodos | Grupos de los archivos de 2014–2017 sin el tema, evaluados en los archivos de 2018–2021 |
| SAI sobre tasas | Igual que "sin el tema", descontada la negatividad de cada votante y autor |
| Sostén | Personas que cambian de grupo al quitar el tema, menos las del control de volumen |
| Intensidad | Proporción de votos negativos (su Antagonism) |

**Tiempo.** Cada año, grupos estimados sin el tema en ese mismo año. Se describe si la
alineación media y la intensidad suben juntas. Son ocho observaciones anuales.
La [auditoría del foro](experiments/01c-derstandard/data.md#fechas) documenta que
los votos carecen de fecha individual. Aquí se usa el año del archivo de origen,
que incluso puede discrepar del año del comentario. El corte entre archivos
no garantiza el orden cronológico de los votos.

**Límite conocido.** El voto va dirigido al autor del comentario. Mide simpatía entre
personas y puede reflejar la reacción al comentario sin revelar una posición sobre el tema.

## Cambios después de ver los datos

El protocolo de arriba no se cumplió tal cual. Con sus grupos, un lado reunía al 95 %
de las personas y la alineación caía de cerca de 0,13 a 0,04 al descontar tasas
individuales. Agregamos entonces una segunda versión, que es la principal aquí.

- **Vínculos ajustados.** Cada pareja pesa por el acuerdo que supera lo esperable según
  cuánto vota en contra cada persona y cuánto rechazo recibe cada autor.
- **Controles posteriores.** Estimamos una línea por tema, examinamos las parejas
  sin votos fuera de la sección y ajustamos el volumen de votos por año.

Fraxanet et al. exigen además una varianza menor que 10⁻⁴ por pareja. Aquí bastan
tres votos. Por eso el 95/5 no prueba un defecto de sus grupos.

## Resultado por tema

Las tres primeras medidas descuentan tasas individuales. «Sin el tema» usa la línea
de las demás secciones. «Solo aquí» restringe la puntuación a parejas sin votos en
otras secciones del panel en todo el período. Pueden tener votos previos entre sí
en la sección y compartir vecinos. «Línea propia» mide el acuerdo balanceado entre
los bandos de la sección y los de las demás, tras orientar los signos. Se toman
400.000 votos en promedio o todos los disponibles si hay menos. El valor 0,5
corresponde a la referencia de azar antes de elegir la orientación.

| Sección | Sin el tema | Solo aquí | Archivos 2018–2021 | Línea propia | Votos negativos |
|---|---:|---:|---:|---:|---:|
| Diskurs | 0,261 | 0,183 | 0,198 | 0,82 | 14,1 % |
| Inland | 0,239 | 0,176 | 0,159 | 0,80 | 16,4 % |
| Panorama | 0,224 | 0,169 | 0,174 | 0,80 | 19,1 % |
| International | 0,194 | 0,149 | 0,182 | 0,69 | 20,8 % |
| dieStandard | 0,193 | 0,168 | 0,156 | 0,74 | 16,7 % |
| Video | 0,176 | 0,126 | 0,125 | 0,64 | 19,3 % |
| Etat (medios) | 0,166 | 0,118 | 0,139 | 0,74 | 14,4 % |
| Kultur | 0,129 | 0,083 | 0,121 | 0,67 | 15,5 % |
| Wirtschaft | 0,118 | 0,081 | 0,101 | 0,59 | 16,8 % |
| Immobilien | 0,088 | 0,062 | 0,072 | 0,65 | 15,0 % |
| Wissenschaft | 0,077 | 0,057 | 0,066 | 0,61 | 14,1 % |
| Web | 0,066 | 0,039 | 0,058 | 0,54 | 13,7 % |
| Karriere | 0,053 | 0,034 | 0,042 | 0,56 | 10,8 % |
| Gesundheit | 0,049 | 0,036 | 0,039 | 0,57 | 15,5 % |
| Lifestyle | 0,038 | 0,026 | 0,029 | 0,57 | 12,3 % |
| Sport | 0,027 | 0,016 | 0,025 | 0,51 | 15,1 % |

- **Diskurs, Inland y Panorama muestran el mayor acuerdo entre bandos.** Una
  [muestra de todas las secciones](derstandard-align-rates-alone.csv) con 400.000
  votos en promedio llega a 0,74.
- **Estabilidad al retirar una sección.** Entre las personas clasificadas en
  ambos ajustes, cambia de grupo [hasta el 7 %](derstandard-align-rates-sections.csv),
  frente al 5 % al retirar un volumen similar de votos al azar.
- **Parejas sin votos fuera de la sección.** Su [alineación](derstandard-align-rates-strangers.csv)
  conserva entre el 59 % y el 87 % del valor de la muestra completa de esa
  sección. Al reasignar grupos dentro de estratos de actividad, el máximo de
  diez sorteos por sección no supera 0,006.

## ¿Aumenta la polarización cuando los temas se alinean?

Media de las [14 secciones con al menos 20.000 votos cada año](derstandard-align-rates-years-equal.csv).
El muestreo binomial limita el volumen esperado de ajuste a 2,5 millones de
votos por año y sección evaluada.

| | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alineación | 0,046 | 0,063 | 0,114 | 0,120 | 0,150 | 0,126 | 0,110 | 0,118 |
| Votos negativos | 16,4 % | 15,7 % | 15,2 % | 15,5 % | 15,6 % | 15,3 % | 16,1 % | 15,6 % |

La alineación se triplicó hasta 2018 y luego bajó en parte. Los votos negativos casi no
cambiaron (Spearman −0,67, p = 0,07, ocho años). Una mayor alineación en este
panel puede coexistir con una proporción estable de votos negativos.

**Salud se sumó a la línea en 2021.** Entre 2014 y 2019 su alineación no pasó de 0,031.
Subió a 0,051 en 2020 y a 0,175 en 2021. Coincide con la pandemia, sin probar la causa.

## Qué aportaríamos a Fraxanet et al.

1. La alineación de cada tema con una línea estimada sin ese tema.
2. La separación entre bandos y tasas individuales, que cambia el orden de los temas.
   Entre 15 secciones, la correlación de rangos con sus valores es 0,55. Es 0,81 con la
   versión sin ajustar, lo que sugiere, sin demostrarlo, que las tasas influyen allí.
3. La comparación entre períodos de archivo y en parejas sin relación fuera de la sección.
4. La línea reestimada cada año, que ellos dejan como trabajo futuro.

## Límites

- La versión principal se eligió tras ver la primera. DerStandard no
  conserva períodos sin abrir, así que confirmar exige otra fuente.
- El panel de unas 13.000 personas exige actividad en los ocho años. La permanencia
  hasta 2021 y el volumen acumulado por sección no se conocían en 2017.
- La línea no tiene interpretación política comprobada (Cl4).
- No hay intervalos de confianza por tema. Las secciones comparten personas.
  El SAI solo puntúa votos cuyos dos extremos tienen bando asignado. Los
  denominadores pueden variar entre ajustes y los totales de votos en las
  tablas no descuentan estas abstenciones del modelo.
- El ajuste de tasas es aditivo y se calcula en los mismos votos que se puntúan,
  incluidos los del período 2018–2021. Sirve para describir la asociación
  residual dentro de esa muestra.
- El análisis espectral auxiliar queda fuera de la evidencia reproducible hasta
  incorporar el programa que lo generó. Sigue abierta la cuestión de cuántos
  ejes organizan las secciones.

## Reproducción

```bash
export PYTHONPATH=.:python OPENBLAS_NUM_THREADS=1
python -m scripts.derstandard_align sections --ties paper
python -m scripts.derstandard_align sections --ties rates
python -m scripts.derstandard_align alone --ties rates
python -m scripts.derstandard_align strangers --ties rates
python -m scripts.derstandard_align years --ties rates
python -m scripts.derstandard_align years --ties rates --equal
```

Se requiere DuckDB y la [conversión previa a Parquet](experiments/01c-derstandard/data.md).
Cada parte tarda de uno a tres minutos y usa hasta 7 GB. Las tablas quedan en
`derstandard-align-*.csv`. Al reconstruir la caché, el orden de las filas de
DuckDB puede variar y alterar los sorteos aun con semillas fijas.

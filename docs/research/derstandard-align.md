# ¿Qué temas sostienen la línea fundamental de DerStandard?

Ensayo exploratorio del 28 de diciembre de 2026. Parte de
[Fraxanet et al. (2024)](https://doi.org/10.1093/pnasnexus/pgae276) y usa los votos
públicos del foro, ya explorados en otros experimentos.

## Protocolo escrito antes de calcular

**Qué hacen ellos.** Estiman dos grupos con toda la red de 2014 a 2021 y miden en cada
tema el índice SAI, la baja de la frustración frente a barajar los signos. El tema
evaluado parece participar en la estimación de los grupos. No vimos un control que lo
excluya. Dejan para después seguir la calidad de la partición en el tiempo.

**Datos.** Votos de 2014 a 2021 entre personas que votaron cada año. Tema: primera
etiqueta del artículo. Se omiten los temas con menos de 200.000 votos en este panel.

**Grupos.** Un vínculo por pareja con al menos tres votos. Es positivo si la media de
Beta(1 + positivos, 2 + negativos) pasa de 0,6 y negativo si baja de 0,4. Dos grupos
que minimizan la frustración, con búsqueda local desde el eje espectral y 5 inicios al
azar. Es una aproximación a su método, no una réplica.

| Medida por tema | Pregunta |
|---|---|
| SAI con el tema | La versión de ellos |
| SAI sin el tema | ¿Se alinea con la línea que forman los demás? (Align, Cl2) |
| SAI con control de volumen | Quita al azar los mismos votos, para separar circularidad de falta de datos |
| SAI futuro | Grupos de 2014–2017 sin el tema, evaluados en 2018–2021 (Cl2 y Cl3) |
| SAI sobre tasas | Igual que "sin el tema", descontada la negatividad de cada votante y autor |
| Sostén | Personas que cambian de grupo al quitar el tema, menos las del control de volumen |
| Intensidad | Proporción de votos negativos (su Antagonism) |

**Tiempo.** Cada año, grupos estimados sin el tema en ese mismo año. Se describe si la
alineación media y la intensidad suben juntas. Son ocho años: no permite inferir causa.

**Límite conocido.** El voto va dirigido al autor del comentario. Mide simpatía entre
personas, no posición sobre el tema.

## Cambios después de ver los datos

El protocolo de arriba no se cumplió tal cual. Con sus grupos, un lado reunía al 95 %
de las personas y la alineación caía de cerca de 0,13 a 0,04 al descontar tasas
individuales. Agregamos entonces una segunda versión, que es la principal aquí:

- **Vínculos ajustados.** Cada pareja pesa por el acuerdo que supera lo esperable según
  cuánto vota en contra cada persona y cuánto rechazo recibe cada autor.
- **Cuatro controles nuevos:** la línea de cada tema por sí solo, parejas que nunca se
  votaron fuera del tema, igual volumen por año y dominio del primer eje.

No es una réplica de Fraxanet. Ellos exigen además una varianza menor que 10⁻⁴ por
pareja; aquí bastan tres votos. Por eso el 95/5 no prueba un defecto de sus grupos.

## Resultado por tema

Todas las columnas de alineación descuentan tasas individuales. "Sin el tema" usa la
línea de los demás temas. "Desconocidos" son parejas sin votos fuera del tema.
"Línea propia" es el acuerdo entre la línea que dibuja el tema con 400.000 votos (o
todos los suyos, si tiene menos) y la de los demás; 0,5 equivale al azar.

| Sección | Sin el tema | Desconocidos | Futuro 2018–2021 | Línea propia | Votos negativos |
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

- **Hay una línea dominante, no única.** El primer eje vale 0,72 y el segundo 0,52;
  con signos al azar, 0,39 y 0,35. El primero coincide en 95 % con los grupos. El
  segundo y el cuarto se concentran en unas 4 personas y el tercero en unas 139.
- **Diskurs, Inland y Panorama la dibujan mejor.** Una muestra de todas las secciones
  con 400.000 votos llega a 0,74.
- **Ninguna sección la sostiene sola.** Al quitar una cambia de grupo el 7 % de las
  personas como máximo, frente a 5 % al quitar al azar los mismos votos.
- **No es solo afinidad entre parejas.** Entre desconocidos queda entre 59 % y 87 % del
  valor. Al repartir los grupos al azar no pasa de 0,006.

## ¿Aumenta la polarización cuando los temas se alinean?

Media de 14 secciones, con igual volumen de votos para estimar la línea de cada año:

| | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alineación | 0,046 | 0,063 | 0,114 | 0,120 | 0,150 | 0,126 | 0,110 | 0,118 |
| Votos negativos | 16,4 % | 15,7 % | 15,2 % | 15,5 % | 15,6 % | 15,3 % | 16,1 % | 15,6 % |

La alineación se triplicó hasta 2018 y luego bajó en parte. Los votos negativos casi no
cambiaron (Spearman −0,67, p = 0,07, ocho años). **Creció el orden del conflicto, no su
cantidad.** Esto no apoya que un conflicto más alineado traiga más negatividad.

**Salud se sumó a la línea en 2021.** Entre 2014 y 2019 su alineación no pasó de 0,031;
subió a 0,051 en 2020 y a 0,175 en 2021. Coincide con la pandemia, sin probar la causa.

## Qué aportaríamos a Fraxanet et al.

1. La alineación de cada tema con una línea estimada sin ese tema.
2. La separación entre bandos y tasas individuales, que cambia el orden de los temas.
   Entre 15 secciones, la correlación de rangos con sus valores es 0,55. Es 0,81 con la
   versión sin ajustar, lo que sugiere, sin demostrarlo, que las tasas influyen allí.
3. La prueba hacia el futuro y entre desconocidos.
4. La línea reestimada cada año, que ellos dejan como trabajo futuro.

## Límites

- Exploratorio: la versión principal se eligió tras ver la primera. DerStandard no
  conserva períodos sin abrir, así que confirmar exige otra fuente.
- Solo cuenta a unas 13.000 personas que votaron cada año. El voto mide simpatía hacia
  un comentario y su autor, no posición sobre el tema.
- La línea no tiene interpretación política comprobada (Cl4).
- No hay intervalos de confianza por tema. Las secciones comparten personas.
- El ajuste de tasas es aditivo y se calcula en los mismos votos que se puntúan.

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

Cada parte tarda de uno a tres minutos y usa hasta 7 GB. Las tablas quedan en
`derstandard-align-*.csv`. El dominio de los ejes se calculó con un programa auxiliar
que no está en el repositorio.

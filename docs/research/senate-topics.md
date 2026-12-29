# Senado de EE. UU. · ¿Cada votación tiene un tema?

Preparación de datos. Empezó con la réplica del issue #33 (congresos 101–118) y
ahora cubre también 1945–1988. Describe solo cobertura: no se estimaron ejes,
bandos ni diferencias por partido. Del voto individual solo se comprobó que las
sumas coincidan con el resultado oficial.

**Resultado para 1945–1988 (congresos 79–100).** El 92,6 % de las votaciones que
no son nominaciones tiene un proyecto, y el 99,6 % de esas tiene un tema. Hay
2.513 proyectos distintos con alguna votación disputada. En dos muestras, 80
votaciones en total, eran correctos 78 temas y 78 proyectos.

**Resultado para 1989–2022 (congresos 101–117).** El 97,8 % de las votaciones que
no son nominaciones tiene un proyecto, y el 99,7 % de esas tiene un tema. En los
congresos 101 a 114 hay entre 5 y 17 temas por congreso con al menos 15
votaciones disputadas. El tema es más aproximado: en una muestra de 29
votaciones, 22 estaban bien clasificadas.

## Qué se puede usar

| Congresos | Años | Estado |
|---|---|---|
| 79–100 | 1945–1988 | **Abierto, para desarrollar.** El [experimento 10](experiments/10-divides/README.md) ya midió con estos votos si los bandos persisten, sin temas. No sirve para confirmar. |
| 101–114 | 1989–2016 | **Reserva cerrada.** El [DF4](../df4.md) ya analizó las redes agregadas hasta el congreso 110, con partido. Ahí solo queda sin ver la transferencia entre temas. |
| 115–117 | 2017–2022 | Ya usados en pilotos. |
| 118 | 2023–2024 | Sin tema principal. Solo tiene el área CRS. |

`load_votes()` entrega los votos del primer grupo y rechaza cualquier otro
congreso. Abrir la reserva exige fijar antes un protocolo.

## Fuentes

| Fuente | Qué aporta | Congresos |
|---|---|---|
| [Voteview](https://voteview.com/data) | Votaciones, número de proyecto y voto de cada senador | 79–118 |
| [Policy Agendas Project](https://www.comparativeagendas.net/us), votaciones | Un tema por votación, entre 21 | 79–117, salvo el 83 |
| Policy Agendas Project, proyectos | Título y tema del proyecto, para contrastar | 80–114 |
| [GovInfo BILLSTATUS](https://www.govinfo.gov/bulkdata/BILLSTATUS) | Título, área legislativa (CRS) y votaciones de cada proyecto | 108–118 |

Todas se descargan sin clave (700 MB). El dominio del Congressional Bills
Project redirige hoy a una página ajena y no se usó. GovInfo no publica
estos archivos antes del congreso 108.

## Reglas

- **Proyecto.** Número que entrega Voteview (`S`, `HR` y resoluciones). Desde el
  108 se contrasta con las votaciones que GovInfo anota en cada proyecto.
- **Tema principal** (`policy_area`). El de la votación según Policy Agendas. Una
  enmienda sobre armas dentro de un presupuesto puede así recibir su propio
  tema. Si falta, se usa el del proyecto (4 casos, más el congreso 83).
- **Área del proyecto** (`crs_policy_area`). La de CRS, en columna aparte. Usa
  otra lista de áreas y no se mezcla con la anterior.
- **Tipo de votación.** Enmienda, cierre de debate, aprobación, procedimiento,
  nominación, tratado, juicio político y asistencia. Una moción para descartar
  una enmienda cuenta como enmienda. El cierre de debate de una nominación
  cuenta como nominación.
- **Sin tema.** Nominaciones, juicios políticos, asistencia y votaciones sin
  número, salvo enmiendas a tratados.
- **Disputada.** La minoría reúne al menos el 5 % de los votos emitidos.

### Antes de 1989

Voteview no registra la pregunta que se vota y abrevia los números de proyecto.
Por eso cambian cuatro reglas:

- **Proyecto.** Se reconocen las abreviaturas antiguas, como `SRE`, `HJR` o `SCR`.
  Si falta el número, se lee del texto de la votación (749 casos). Donde existen
  los dos, coinciden en el 98,6 % de 11.922. Si difieren, vale el que nombren más
  votaciones de ese congreso, porque el archivo recorta números: `HJR116` es la
  H.J. Res. 1163.
- **Tipo de votación.** Se deduce del texto. En el congreso 101, que trae texto y
  pregunta, ambas reglas dan el mismo tipo en 603 de 638 votaciones.
- **Congreso 83 (1953–1954).** El archivo de Policy Agendas tiene los temas
  corridos entre 3 y 11 filas: el estado para Hawái figura como agricultura. Se
  descartaron y se usa el tema del proyecto, que cubre 199 de 271 votaciones. Los
  demás congresos se revisaron de 50 en 50 votaciones y no apareció otro tramo
  corrido. El 79 no tiene temas de proyecto con que comparar: se leyeron 36 de sus
  votaciones y los temas concuerdan.
- **Senadores.** Strom Thurmond aparece hasta 1964 con el código 99369, parecido al
  de los presidentes. Cuenta como senador, y así las sumas coinciden con el
  resultado oficial en las 13.980 votaciones. Thurmond y Wayne Morse tienen dos
  códigos porque cambiaron de partido. `load_votes()` los une.

## Cobertura

| Congresos | Votaciones | Nominaciones | Con proyecto | Con tema | Con área CRS, entre las que tienen proyecto |
|---|---:|---:|---:|---:|---:|
| 79–88 | 3.439 | 79 | 3.189 (92,7 %) | 3.236 (94,1 %) | Sin datos |
| 89–100 | 10.541 | 245 | 9.459 (89,7 %) | 9.904 (94,0 %) | Sin datos |
| 101–107 | 4.748 | 241 | 4.388 (92,4 %) | 4.433 (93,4 %) | Sin datos |
| 108–114 | 4.318 | 780 | 3.499 (81,0 %) | 3.519 (81,5 %) | 100 % |
| 115–117 | 2.268 | 1.401 | 833 (36,7 %) | 827 (36,5 %) | 100 % |
| 118 | 691 | 460 | 215 (31,1 %) | 0 | 100 % |
| **Total** | **26.005** | **3.206** | **21.583 (83,0 %)** | **21.919 (84,3 %)** | |

La caída reciente se debe a las nominaciones. Hay más votaciones con tema que
con proyecto porque los tratados también tienen tema.

De los 4.547 vínculos que GovInfo permite revisar, confirma 4.492 (98,8 %), no
menciona 55 y no contradice ninguno. Antes del 108 el vínculo depende solo
de Voteview.

### Proyectos para estudiar la transferencia, 1945–1988

Las votaciones de un mismo proyecto no son independientes. El 62 % de los
proyectos tiene dos o más, y la Ley de Derechos Civiles de 1964 llega a 120.
`load_votes()` toma la primera votación disputada de cada uno. Quedan 2.513
proyectos y 434 senadores.

| Tema | 1945–52 | 1953–60 | 1961–68 | 1969–76 | 1977–82 | 1983–88 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Administración pública | 73 | 54 | 82 | 107 | 59 | 47 | 422 |
| Defensa | 47 | 27 | 38 | 65 | 42 | 42 | 261 |
| Asuntos internacionales | 28 | 20 | 34 | 50 | 47 | 29 | 208 |
| Transporte | 12 | 21 | 34 | 48 | 29 | 18 | 162 |
| Macroeconomía | 18 | 17 | 20 | 31 | 39 | 33 | 158 |
| Tierras públicas | 17 | 29 | 25 | 34 | 27 | 11 | 143 |
| Agricultura | 18 | 29 | 26 | 27 | 20 | 21 | 141 |
| Comercio interno | 17 | 15 | 20 | 42 | 21 | 14 | 129 |
| Energía | 7 | 14 | 6 | 41 | 41 | 12 | 121 |
| Trabajo | 22 | 15 | 22 | 34 | 13 | 9 | 115 |
| Derechos civiles | 8 | 9 | 19 | 35 | 17 | 13 | 101 |
| Otros nueve | 58 | 43 | 89 | 178 | 114 | 70 | 552 |

Cinco temas tienen al menos 15 proyectos en todos los tramos: administración
pública, defensa, asuntos internacionales, macroeconomía y agricultura. El tema
de la votación elegida es el más frecuente de su proyecto en el 92 % de los casos.

### Temas con al menos 15 votaciones disputadas

Entre 1945 y 1988 hay de 4 a 17 por congreso. Desde 1989:

| Congreso | Temas | Sin un proyecto dominante | Áreas CRS |
|---|---:|---:|---:|
| 101 | 14 | 9 | |
| 102 | 12 | 10 | |
| 103 | 14 | 14 | |
| 104 | 17 | 15 | |
| 105 | 11 | 9 | |
| 106 | 12 | 10 | |
| 107 | 10 | 4 | |
| 108 | 11 | 9 | 7 |
| 109 | 11 | 8 | 8 |
| 110 | 13 | 12 | 10 |
| 111 | 8 | 7 | 8 |
| 112 | 8 | 7 | 8 |
| 113 | 5 | 5 | 5 |
| 114 | 11 | 7 | 6 |
| 115 | 4 | 4 | 4 |
| 116 | 3 | 3 | 4 |
| 117 | 10 | 9 | 4 |
| 118 | 0 | 0 | 3 |

«Sin un proyecto dominante» exige que ningún proyecto aporte más de la mitad de
las votaciones disputadas del tema. En los 14 congresos del 101 al 114 llegan a 15:

- administración pública, defensa y macroeconomía en los 14;
- salud en 13 y comercio interno en 11;
- transporte, justicia y trabajo en 10;
- asuntos internacionales, educación y tierras públicas en 8.

Vivienda y cultura no llegan en ninguno. El
[CSV](senate-topics.csv) trae los conteos por tema y congreso.

## Revisión de vínculos

Las muestras son al azar y las leyó un modelo de lenguaje, no una persona.

**1945–1988, 40 votaciones, semilla 79.** El proyecto es correcto en las 40 (intervalo
de 95 %: 91 a 100 %) y el tema en 39 (87 a 100 %). El error es 95-572. Es una enmienda
sobre reservas de estaño y cobre que quedó con el tema del proyecto, tierras públicas.

**Una muestra anterior de otras 40** sirvió para corregir el código, y por eso el
comando ya no la reproduce. Tenía un tema y dos proyectos equivocados:

- 83-133 trataba de precios de la lana y figuraba como justicia. Así se descubrieron
  los temas corridos del congreso 83. Ahora lleva el de su proyecto, comercio exterior.
- 93-1053 tiene el número recortado, y en 95-632 el número y el texto nombran
  proyectos distintos. Los dos siguen mal.

**1989–2024, 30 votaciones, semilla 33.** En 29 el texto concuerda con el proyecto.
El otro (106-100) no trae descripción.

El tema se pudo revisar en 29, porque uno solo tiene área CRS, que es correcta:

- **22 correctos** (76 %, intervalo de 95 %: 58 a 88 %).
- **3 dudosos.** 104-102 y 117-322 figuran como administración pública y tratan
  de reemplazo de huelguistas y datos tributarios. 117-349 figura como
  macroeconomía y trata de pagos a condados con tierras federales.
- **3 errores.** 114-321 trata de armas y figura como salud, 101-463 de comercio
  textil y figura como administración pública, 105-343 de seguros de salud
  y figura como derechos civiles.
- **1 sin texto suficiente.** 106-100.

## Límites

- **Derechos civiles tiene pocos proyectos.** Son 101 en 44 años, y menos de diez
  por tramo antes de 1961. Alcanza para describirlo, no para exigirle potencia en
  cortes cortos.
- **Un mismo asunto puede contar dos veces.** La ley de la Cámara y su gemela del
  Senado llevan números distintos. Tampoco se unen los proyectos que se
  reintroducen en otro congreso.
- **El tema tiene ruido.** En votaciones que no son enmiendas, el tema de la
  votación coincide con el del proyecto en 76 % de 2.883 casos antes de 1989 y en
  71 % de 2.165 entre 1989 y 2016. Parte de la diferencia es legítima, porque un
  proyecto puede cambiar de contenido.
  En el 114 la coincidencia baja a 36 %. Frente a CRS, con una equivalencia
  aproximada entre listas, va de 53 a 69 % según el congreso.
- **Administración pública es un cajón amplio.** Reúne el 14 % de las votaciones
  disputadas con tema. CRS concentra las suyas en presupuesto.
- **Congreso 118 sin tema principal.** En el archivo público los temas están
  junto a números de otras votaciones. Se descartó completo. Queda el área CRS.
- **Las 15 votaciones no son independientes.** Muchas son enmiendas a un mismo
  proyecto.
- **Votos de senadores.** Voteview incluye la posición del presidente como si
  fuera un miembro más. Se retiró. También cambia el identificador de quien
  cambia de partido, incluso dentro de un congreso. Desde 1989 no se unieron.
- **Congresos 115 a 117.** Ya se usaron en pilotos. Los nuevos deben elegirse
  antes de ver resultados.

## Reproducir

```bash
.venv/bin/python -m scripts.senate_topics --sample 30 --seed 33
.venv/bin/python -m scripts.senate_topics --sample 40 --seed 79 --span 79 100
```

La primera vez descarga los archivos en unos 6 minutos. Después tarda 25
segundos y usa 490 MB de memoria. Guarda `data/interim/senate_topics.parquet`,
una fila por votación, y `data/interim/senate_votes.parquet`, con +1 a favor,
−1 en contra y 0 en los demás casos (ausente, presente o pareado).

Después, un estudio carga los votos abiertos así:

```python
from scripts.senate_topics import load_votes

votes = load_votes(80, 97)  # event, actor, choice, topic, year, congress, bill, date
```

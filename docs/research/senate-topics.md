# Senado de EE. UU. · ¿Cada votación tiene un tema?

Preparación de datos para la réplica del issue #33. Describe solo cobertura: no
se estimaron ejes, bandos ni diferencias por partido. Del voto individual solo
se comprobó que las sumas coincidan con el resultado oficial.

**Resultado.** Entre los congresos 101 y 117 (1989–2022), el 97,8 % de las
votaciones que no son nominaciones tiene un proyecto, y el 99,7 % de esas tiene
un tema. En los congresos 101 a 114, que ningún piloto usó, hay entre 5 y 17
temas por congreso con al menos 15 votaciones disputadas. El tema es
aproximado: en una muestra de 29 votaciones, 22 estaban bien clasificadas.

## Fuentes

| Fuente | Qué aporta | Congresos |
|---|---|---|
| [Voteview](https://voteview.com/data) | Votaciones, número de proyecto y voto de cada senador | 101–118 |
| [Policy Agendas Project](https://www.comparativeagendas.net/us), votaciones | Un tema por votación, entre 21 | 101–117 |
| Policy Agendas Project, proyectos | Título y tema del proyecto, para contrastar | 101–114 |
| [GovInfo BILLSTATUS](https://www.govinfo.gov/bulkdata/BILLSTATUS) | Título, área legislativa (CRS) y votaciones de cada proyecto | 108–118 |

Todas se descargan sin clave (660 MB). El dominio del Congressional Bills
Project redirige hoy a una página ajena y no se usó. GovInfo no publica
estos archivos antes del congreso 108.

## Reglas

- **Proyecto.** Número que entrega Voteview (`S`, `HR` y resoluciones). Desde el
  108 se contrasta con las votaciones que GovInfo anota en cada proyecto.
- **Tema principal** (`policy_area`). El de la votación según Policy Agendas. Una
  enmienda sobre armas dentro de un presupuesto puede así recibir su propio
  tema. Si falta, se usa el del proyecto (2 casos).
- **Área del proyecto** (`crs_policy_area`). La de CRS, en columna aparte. Usa
  otra lista de áreas y no se mezcla con la anterior.
- **Tipo de votación.** Enmienda, cierre de debate, aprobación, procedimiento,
  nominación, tratado, juicio político y asistencia. Una moción para descartar
  una enmienda cuenta como enmienda. El cierre de debate de una nominación
  cuenta como nominación.
- **Sin tema.** Nominaciones, juicios políticos, asistencia y votaciones sin
  número, salvo enmiendas a tratados.
- **Disputada.** La minoría reúne al menos el 5 % de los votos emitidos.

## Cobertura

| Congresos | Votaciones | Nominaciones | Con proyecto | Con tema | Con área CRS, entre las que tienen proyecto |
|---|---:|---:|---:|---:|---:|
| 101–107 | 4.748 | 241 | 4.388 (92,4 %) | 4.433 (93,4 %) | Sin datos |
| 108–114 | 4.318 | 780 | 3.499 (81,0 %) | 3.519 (81,5 %) | 100 % |
| 115–117 | 2.268 | 1.401 | 833 (36,7 %) | 827 (36,5 %) | 100 % |
| 118 | 691 | 460 | 215 (31,1 %) | 0 | 100 % |
| **Total** | **12.025** | **2.882** | **8.935 (74,3 %)** | **8.779 (73,0 %)** | |

La caída reciente se debe a las nominaciones. Hay más votaciones con tema que
con proyecto porque los tratados también tienen tema.

De los 4.547 vínculos que GovInfo permite revisar, confirma 4.492 (98,8 %), no
menciona 55 y no contradice ninguno. Antes del 108 el vínculo depende solo
de Voteview.

### Temas con al menos 15 votaciones disputadas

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

## Revisión de 30 vínculos

Muestra al azar con semilla 33, leída por un modelo de lenguaje y no por una
persona. En 29 el texto concuerda con el proyecto. El otro (106-100) no trae
descripción.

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

- **El tema tiene ruido.** En votaciones que no son enmiendas, el tema de la
  votación coincide con el del proyecto en 71 % de 2.165 casos. Parte de la
  diferencia es legítima, porque un proyecto puede cambiar de contenido.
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
  cambia de partido, incluso dentro de un congreso.
- **Congresos 115 a 117.** Ya se usaron en pilotos. Los nuevos deben elegirse
  antes de ver resultados.

## Reproducir

```bash
.venv/bin/python -m scripts.senate_topics --sample 30 --seed 33
```

La primera vez descarga los archivos en unos 6 minutos. Después tarda 16
segundos y usa 360 MB de memoria. Guarda `data/interim/senate_topics.parquet`,
una fila por votación, y `data/interim/senate_votes.parquet`, con +1 a favor,
−1 en contra y 0 en los demás casos (ausente, presente o pareado).

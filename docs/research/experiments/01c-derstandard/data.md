# 01c · Datos, esquema y transformaciones

**Fuente.** Fraxanet y colaboradores, [DerStandard](https://doi.org/10.82201/RVQGUG)
(CC BY 4.0), copia en
[Hugging Face](https://huggingface.co/datasets/bpalacios/derstandard-dataset) fijada por
revisión en [fetch_derstandard.py](../../../../scripts/fetch_derstandard.py).
El zip pesa 6.497.114.655 bytes y su SHA-256
(`812d82247230b5a907f203ee5ada8b8ffad498ff340980b1b64b3bb05a1b1d07`) se verificó el
24 de diciembre de 2026. Ningún dato original ni individual entra en Git.

## Parquet por año y mes

`scripts/derstandard_parquet.py` extrae una tabla cada vez, la convierte con DuckDB
(zstd) y borra el TSV temporal. Ocupa 4 GB en `data/interim/derstandard/`.

| Tabla | Partición | Columnas |
|---|---|---|
| `votes` | `year=/month=` | `Comment_Id`, `Voter_Id`, `Author_Id` (texto), `Pos`, `Neg` (0/1) |
| `comments` | `year=/month=` | `Comment_Id`, `Author_Id`, `Is_Reply`, `Parent_Id`, `Thread_Level`, `Origin_Parent_Id`, `Timestamp` (unix), `Article_Id`, `Votes_Pos`, `Votes_Neg` |
| `articles` | `year=` | `Article_Id`, `Topic_1`, `Topic_2`, `Topic_3`, `Topic_Labels`, `Timestamp` |

Nombres, identificadores y valores son los originales. El único cambio de contenido es
que `NA` pasa a nulo. La partición es la del **archivo de origen**. No coincide siempre
con el mes del comentario: un archivo contiene también comentarios posteriores.

## Cohortes para el experimento

`scripts/derstandard_01c_data.py` crea `01c/NNN/`, un directorio por mes del
`Timestamp` del comentario en hora de Viena (000 = enero de 2013), con vectores
binarios. Transformaciones, todas sin pérdida para el signo:

- Se quitan votos sin votante, comentarios repetidos y repeticiones de un mismo
  votante en un comentario (ninguna contradictoria).
- `sign = Pos − Neg`. Personas y artículos pasan a códigos enteros.
- `first` es el primer mes con comentarios del artículo, para excluir del objetivo
  artículos ya comentados.
- Comentarios anteriores a 2013 se cuentan en enero de 2013 (antecedente). Los de 2023
  quedan fuera.

## Auditoría

[`audit.csv`](audit.csv) tiene una fila por archivo mensual
(`scripts/derstandard_audit.py`).

| Comprobación | Resultado |
|---|---|
| Votos | 412.511.165, igual que el resumen del autor |
| Comentarios (filas) | 75.644.850; 259.521 repetidos |
| Votos sin votante / sin autor | 6,6 % / 7,6 % (cuentas borradas) |
| Votos sin votante en 2013 → 2022 | 12,8 % → 4,2 % |
| Votos positivos en 2013 → 2022 | 69,6 % → 79,1 % |
| Valores de voto inválidos, autovotos | 0, 0 |
| Repeticiones votante–comentario | 1.530.246, ninguna contradictoria |
| Votos sin comentario / sin artículo | 0 / 0,4 % |
| Comentarios fuera del mes de su archivo | 4,1 % |

## Fechas

**Los votos no tienen fecha.** `users_file` trae la primera y última fecha de voto de
cada persona, así que las fechas existieron pero no se publicaron por voto. Cada voto
hereda la fecha de su comentario, que es su cota inferior. Hay comentarios con fecha
posterior a marzo de 2020 asociados a artículos antiguos, y la recogida fue en
2021–2023. Por tanto se evalúan cohortes de comentarios: un voto de la cohorte de
entrenamiento pudo emitirse durante la cohorte de prueba. La exclusión de artículos ya
comentados separa discusiones, no garantiza el orden temporal de los votos.

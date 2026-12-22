# Descubrimiento abierto de temas en textos de aristas

Cada extracto con su contexto es un documento. Dos aristas respaldadas por
el mismo texto de una noticia comparten documento. Fragmentos distintos de
una noticia pueden pertenecer a temas distintos. El vocabulario se aprende
del corpus. La unidad que podría convertirse en capa es el asunto de la
interacción. Un grupo dominado por una persona o un medio requiere revisión.

El módulo reutilizable vive en [edge_topics.py](../../python/signed_roles/builders/edge_topics.py).
La [entrada de consola](../../scripts/cluster_edges.py) aporta el adaptador
para Chile v5 y admite otros dominios mediante Parquet. Esto permite usar
el mismo código de embeddings y agrupamiento en varios estudios y conservar
la trazabilidad hacia las aristas.

## Instalación local

Desde la raíz de la rama `docs/multiplex-research-roadmap`, con
[uv](https://docs.astral.sh/uv/getting-started/installation/) y Python 3.12,
estos comandos sirven en PowerShell y Bash. Para una GPU NVIDIA con controlador
compatible con CUDA 12.8 usar

```sh
uv venv --python 3.12
uv pip install --torch-backend cu128 -e ".[clustering]"
uv run --no-sync python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

Si ya hay un entorno .venv para el proyecto, usarlo desde el segundo comando.
Para detección automática del backend en lugar de cu128, usar
`uv pip install --torch-backend auto -e ".[clustering]"`.
El programa permite elegir cuda, mps o cpu. En modo auto busca CUDA,
después MPS y finalmente CPU. La primera línea informa el dispositivo real.
Con 8 GB de VRAM y 32 GB de RAM la configuración inicial usa lotes de 32,
precisión FP16 en CUDA y hasta 256 tokens. Ante falta de memoria en CUDA
reduce el lote por mitades. El primer arranque descarga los pesos y puede
demorar por la compilación de UMAP.

## Chile v5

La primera ejecución descarga las dos tablas privadas a data/raw/red-v5-chile
usando HF_TOKEN del entorno si faltan archivos. También se pueden copiar
los dos Parquet de la revisión indicada en [Chile v5](chile-v5.md). Para
introducir el token solo en la sesión actual en PowerShell usar

```powershell
$env:HF_TOKEN = [System.Net.NetworkCredential]::new('', (Read-Host 'HF_TOKEN' -AsSecureString)).Password
```

Para Chile v5 propongo comparar la misma muestra con y sin --mask-names.
Esta opción reemplaza por «persona» palabras con inicial mayúscula que
coinciden con nombres o apellidos del padrón. Usa el padrón como diccionario
fijo, incluidos los años posteriores. Puede tapar sustantivos comunes y
dejar siglas, apodos y nombres escritos de otra forma. Los textos siguen
siendo privados. Para estudiar otros dominios usar --input.

Piloto para comprobar la instalación y revisar dos resoluciones en los mismos
5.000 documentos. Con --device cuda el programa se detiene si CUDA falla.

```sh
uv run --no-sync python -m scripts.cluster_edges --device cuda --limit 5000 --batch 32 --minimum 20 50 --mask-names
uv run --no-sync python -m scripts.cluster_edges --device cuda --limit 5000 --batch 32 --minimum 20 50
```

Exploración completa con todos los años disponibles del piloto 2014–2025

```sh
uv run --no-sync python -m scripts.cluster_edges --device cuda --limit 0 --fit-size 30000 --minimum 40 100 --mask-names
```

Para evaluar estabilidad posterior, aprender los temas con noticias anteriores
a 2022 y asignar las demás a esos mismos grupos

```sh
uv run --no-sync python -m scripts.cluster_edges --device cuda --limit 0 --before 2022H1 --fit-size 30000 --minimum 40 100 --mask-names
```

La entrada de Chile incluye a los actores del padrón con extracto localizado
una sola vez y hasta 200 caracteres de contexto a cada lado. Se incluyen
registros neutros en el descubrimiento. La variante de referencia conserva nombres
cuando aparecen en el texto. Las columnas de actor, signo, polaridad y tipo
de relación quedan fuera del vector de entrada. El clasificador por
diccionarios de [la etapa anterior](chile-topics.md) sirve de referencia.

## Corrida completa en CPU

Desde la raíz, con el entorno de temas instalado y acceso a Chile v5,
ejecutar en Bash. Esta revisión del corpus contiene 312.752 fragmentos.
Comprobar ese recuento al cambiar de fuente o revisión. El ajuste usa
30.000 artículos de todos los años y sirve para descubrimiento exploratorio.

```bash
set -e
umask 077
mkdir -p results
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=2
.venv/bin/python -u -m scripts.cluster_edges --device cpu --limit 0 \
  --fit-size 30000 --minimum 40 100 --mask-names --selection eom leaf \
  > results/full-topics.log 2>&1
for method in eom leaf
do
  .venv/bin/python -m scripts.audit_edge_topics --size 312752 --full-selection "$method"
done
```

EOM y leaf comparten una sola proyección UMAP. Los resultados de la corrida en
GPU están en la [auditoría del corpus](corpus-audit.md).

Antes de relanzar, comprobar si sigue activo el proceso de
`scripts.cluster_edges`. Revisar el último bloque con
`tail results/full-topics.log`. Si el proceso se interrumpió, repetir
con los mismos datos, modelo y parámetros para reutilizar los bloques de
embeddings guardados. El registro se sobrescribe al reiniciar. Si el modelo
ya está almacenado en `results/hf`, usar
`export HF_HOME="$PWD/results/hf" HF_HUB_OFFLINE=1` antes del bucle.

Comprobar en cada carpeta `results/edge_topics/audit-312752-{eom,leaf}/`
las tablas `experiment_summary.csv`, `topic_coverage.csv` y
`actor_overlap.csv`. Revisar los grupos según el [piloto](topic-pilot.md)
antes de usar sus asignaciones como capas.

## Otro corpus

```sh
uv run --no-sync python -m scripts.cluster_edges --input data/raw/otro.parquet --limit 0 --minimum 30
```

Incluir article_id, period y text. Para textos independientes usar un
identificador de artículo distinto por fila. Un mismo artículo debe pertenecer
a un solo período. Usar períodos ordenables alfabéticamente, por ejemplo
2020H1. La lista de palabras vacías para nombrar grupos está en español.
El programa usa la posición original de la fila, contando desde cero,
como edge_row. Conservar el orden de la tabla fuente al unir resultados.

## Qué se aprende y cómo revisar el resultado

- E5 small multilingüe codifica el texto con el prefijo query y produce
  vectores normalizados de 384 componentes. La ejecución es local. Los
  bloques de 1.024 documentos se guardan en results/edge_topics/cache.
  Repetir el comando para reanudar. Cambiar el mínimo de HDBSCAN o la
  fecha de corte reutiliza los vectores del mismo lote de textos y dispositivo.
  Cambiar la muestra, la máscara de nombres o el dispositivo genera otra caché.
- BERTopic usa UMAP de cinco dimensiones y HDBSCAN sobre CPU. Se ajusta
  sobre una muestra aleatoria de hasta 30.000 artículos, un extracto por
  artículo. Los demás documentos se asignan en bloques. El mínimo de
  HDBSCAN se refiere al ajuste. Un tema nuevo de años posteriores puede
  quedar fuera o aproximarse a un grupo existente. Para explorar emergencias
  conviene revisar también los documentos sin asignación por período.
- Cada resolución crea una carpeta en results/edge_topics. Abrir topics.csv
  para ver términos y tamaños, periods.csv para cobertura y review.csv
  para proponer nombres a partir de cinco ejemplos de entrenamiento por
  tema como máximo. Los ejemplos tienen alta pertenencia, de modo que una
  evaluación de precisión requiere además casos aleatorios. El grupo -1
  representa observaciones sin asignar. strength expresa pertenencia de
  HDBSCAN y carece de calibración como probabilidad de acierto.
- edge_topics.parquet vincula las aristas con los temas. documents.parquet
  contiene una fila por documento. fit identifica textos del ajuste y
  fit_article permite retirar el artículo completo de una evaluación.
  Para cada validación de clivajes, mantener todos los textos de un artículo
  en la misma partición de datos. Los identificadores de temas son locales
  a cada ajuste. run.json identifica el modelo, parámetros y versiones.
- Para comparar resoluciones revisar coherencia temática, estabilidad al
  variar --seed, cobertura temporal y presencia de actores compartidos.
  Elegir las capas antes de estimar el clivaje. Guardar los productos de
  Chile localmente porque incluyen extractos privados.

## Prueba de ejecución en CPU

El piloto técnico usa la misma muestra de 1.200 fragmentos de 1.196 artículos,
con 1.457 registros de aristas. De ellos, 677 documentos de artículos distintos
anteriores a 2022 sirven para el ajuste. Estas dos llamadas reproducen la
comparación de nombres en esa muestra con la semilla predeterminada 42.

```sh
uv run --no-sync python -m scripts.cluster_edges --device cpu --limit 1200 --before 2022H1 --minimum 12 24
uv run --no-sync python -m scripts.cluster_edges --device cpu --limit 1200 --before 2022H1 --minimum 12 24 --mask-names
```

La prueba independiente de formato empleó 192 textos sintéticos sobre tenis,
astronomía y biodiversidad marina, con 144 artículos para ajuste y 48 posteriores.
Se recuperaron los tres grupos de vocabulario diferenciado. Ese control sirve
para comprobar el recorrido del Parquet hasta la tabla de asignaciones.

En el piloto chileno, los nombres producen diferencias que importan para
la interpretación del clivaje. Con la selección estándar de HDBSCAN (eom)
los términos principales incluyen apellidos y partidos. Al aplicar la máscara,
un grupo de 556 documentos reúne vocabulario político general y otro de 54
se concentra en encuestas y preferencias electorales.

| Mínimo | Nombres | Grupos | Documentos sin asignar |
|---|---|---:|---:|
| 12 | Visibles | 4 | 681 de 1.200 |
| 12 | Enmascarados | 2 | 590 de 1.200 |
| 24 | Visibles | 2 | 579 de 1.200 |
| 24 | Enmascarados | 2 | 590 de 1.200 |

Con mínimo 12 hay 394 documentos clasificados en ambas variantes. El índice
de Rand ajustado entre las particiones en esos documentos es −0,066. El
cambio de nombres afecta fuertemente la agrupación en esta muestra pequeña.
Estos grupos requieren revisión antes de interpretarlos como capas.

Para obtener grupos más específicos añadir `--selection leaf` a la segunda
llamada. Con mínimo 12 se obtuvieron diez grupos y 914 documentos sin asignar.
Con mínimo 24 se obtuvieron seis grupos y 855 sin asignar. Aparecen vocabularios
de encuestas, primarias y reformas, junto a agrupaciones por partido. La
resolución más fina reduce cobertura. Conviene comparar términos, ejemplos y
documentos omitidos antes de fijar las capas.

# Chile v5 · ¿Sobre qué discutieron estos dos actores?

La capa corresponde al asunto de la interacción. El semestre indica cuándo
ocurre y el signo describe la relación. Una noticia sobre una negociación
presupuestaria puede incluir una alianza sobre pensiones y una crítica sobre
salud. Las dos aristas pueden pertenecer a capas distintas. Para evaluar
transferencia, reservar artículos completos y agrupar copias de una misma
noticia antes de dividir la muestra.

## Construcción de capas candidatas

1. Tomar los extractos de respaldo de las relaciones entre actores del padrón
   en 2014–2025. Incluir las neutras en este diagnóstico de texto. Encontrar
   la cita una sola vez en la noticia tras normalizar espacios y recuperar
   hasta 200 caracteres a cada lado. Hay 382.996 registros con contexto
   recuperado de 509.461 (75,2 %). La exclusión puede seleccionar medios
   o períodos con mejor calidad de extracción.
2. Explorar 2014–2021 con TF-IDF y factorización no negativa (NMF) de 32
   componentes, un extracto por noticia y hasta 4.500 por año. Se omiten
   palabras con mayúsculas salvo siglas seleccionadas. Aparecen retiros y
   pensiones, elecciones, procedimientos parlamentarios, frases periodísticas
   y avisos de reproducción. El componente de reformas mezcla educación,
   impuestos, trabajo y pensiones. Usamos estas agrupaciones como ayuda
   de vocabulario. Los diez temas surgen de una adaptación manual de la
   taxonomía de la tesis. Campaña y actividad parlamentaria se pueden
   registrar como contexto transversal.
3. Buscar los diez vocabularios en cada cita y su entorno. Con un único
   tema, distinguir si aparece en la cita o solo alrededor. Con varios,
   marcar mixto. Con cero, dejar pendiente. La clasificación utiliza texto.
   Los identificadores sirven para contar actores y parejas después de
   asignar temas. Se pueden mencionar nombres dentro del texto. Las reglas
   prescinden de nombres de políticos, partidos y etiquetas de polaridad.
4. Comparar la misma regla aplicada al titular sobre idéntico soporte.
   La revisión posterior de 2022–2025 mide cobertura. El período ya
   se exploró en el [piloto de dos temas](chile-v5.md).

## Cobertura y decisiones

Sobre los 382.996 registros localizados, la ventana asigna 79.786 a un
único tema (20,8 %), frente a 47.337 usando el titular (12,4 %). En
21.237 aparece la etiqueta en el extracto y en 58.549 depende del contexto.
Quedan 10.293 mixtos y 292.917 sin coincidencias. Un caso como «ministro
de Salud» puede activar una etiqueta por cargo. Una validación humana
debe comprobar si el asunto de la interacción corresponde a esa cartera.

| Tema en 2022–2025 | Registros | Con mención directa | Noticias | Parejas distintas | Actores |
|---|---:|---:|---:|---:|---:|
| Seguridad | 4.651 | 1.063 | 3.276 | 1.538 | 325 |
| Salud | 4.497 | 1.493 | 2.863 | 1.543 | 351 |
| Pensiones | 4.458 | 946 | 2.876 | 1.342 | 292 |
| Educación | 2.821 | 714 | 1.860 | 1.146 | 323 |

Propongo estas cuatro capas para evaluar comparabilidad y continuidad.
Tienen registros en los 24 semestres. En cada cuatrienio aparecen en las
cuatro capas 105, 183 y 219 actores respectivamente. La composición puede
cambiar entre bloques. En 2022–2025 pensiones y seguridad comparten 252
actores y 20 artículos. Al construir la red firmada habrá que recalcular la
cobertura después de retirar neutros, empates y noticias compartidas.
La selección de temas precede a comparar cuánto se alinean sus bandos.

[Diez temas por cuatrienio](chile-topic-coverage.csv) ·
[Solapamiento de los temas en 2022–2025](chile-topic-common.csv)

## Revisión a ciegas

Cada lector recibe una plantilla interna distinta con los mismos 300 casos
de 2022–2025 y desconoce la predicción del método. La muestra contiene una
relación por artículo, 100 artículos aleatorios y 200 adicionales con 10 por
tema y fuente de la etiqueta (cita o entorno). Mantener la clave aparte.

- Leer el extracto junto a su entorno. El símbolo «…» marca la posición de
  la cita. Usar el titular como contexto adicional. Preguntar qué asunto
  motiva la relación específica. Un cargo por sí solo resulta insuficiente.
- En tema elegir pensiones, seguridad, educacion, salud, tributacion, trabajo,
  migracion, ambiente, constitucion, genero, otro, mixto o insuficiente.
  Usar otro si hay un asunto identificable fuera de la lista, mixto para
  varios asuntos inseparables e insuficiente cuando falta evidencia. En
  confianza indicar alta, media o baja.
- Medir acuerdo y kappa entre lectores antes de discutir diferencias.
  En los 100 casos aleatorios comparar titular y ventana sobre los mismos
  artículos, incluyendo omisiones. En los 200 dirigidos estimar precisión
  por tema y fuente e inspeccionar errores. Diez casos por celda sirven
  como piloto. El muestreo dirigido sobrerrepresenta temas pequeños.
- Congelar el vocabulario después de revisar errores y validar con otra
  muestra. Para la transferencia temática, comparar citas directas y
  ventanas ampliadas, preservando la separación por noticia. El objetivo
  es medir si las capas dividen igual una vez que conocemos su calidad.

## Reproducción interna

Con el extra topics instalado y la versión privada del piloto descargada,
ejecutar desde la raíz

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m scripts.chile_topics
python -m scripts.chile_topic_review
```

El primer comando genera las tablas en results y almacena el contexto en
data/interim. El segundo crea los formularios y la clave en
data/interim/revision_temas y protege archivos ya existentes. El texto y
las claves son de uso interno. El repositorio contiene solo agregados.

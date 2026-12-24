# ¿De dónde sacar las capas temáticas de Chile v5?

Comparación exploratoria para A9, 23 de diciembre de 2026. No se cargó ningún signo.

**Decisión.** Taxonomía predefinida como fuente principal, temas abiertos como
control de robustez y diccionario solo como diagnóstico.
Quedó implementada como [versión 1](policy-layers.md). La ventaja de la
taxonomía está en su diseño. A igual cobertura, su precisión no se distingue de la
de los temas abiertos.

## Qué se comparó

- **Temas abiertos.** Corrida EOM con mínimo 100 de la [auditoría](corpus-audit.md).
  13 de sus 32 grupos nombran un asunto según sus términos. El resto son
  campañas, partidos, trámites, personas o lugares.
- **Taxonomía.** 24 asuntos adaptados de los temas mayores del Comparative Agendas
  Project y cinco categorías de política sin asunto. Los asigna un clasificador
  multilingüe sin entrenamiento propio, `bge-m3-zeroshot-v2.0`, en la GPU local.
  Las categorías y el corte de 0,5 se fijaron antes de ver resultados.
- **Diccionario.** Los [diez vocabularios](chile-topics.md) actuales.

La muestra común son 6.000 extractos al azar con nombres enmascarados.

## Resultados

En una lectura a ciegas de 120 extractos al azar, 33 de los 116 claros (28 %)
tratan un asunto de política pública. Los demás son campaña, partidos, gabinete o
polémicas. Dejar muchos documentos sin asunto es, en buena parte, correcto.

| | Temas abiertos, 13 grupos | Taxonomía, corte 0,5 | Diccionario |
|---|---:|---:|---:|
| Extractos con asunto | 14,8 % | 40,7 % | 19,8 % |
| Relaciones del padrón con asunto | 11,3 % | 31,3 % | 15,1 % |
| Asuntos encontrados, de 33 | 14 | 21 | 12 |
| Asignaciones correctas, muestra al azar | 14/18 | 21/43 | 12/21 |
| Asignaciones correctas, muestra dirigida | 29/33 (73–95 %) | 21/33 (47–78 %) | 22/34 (48–79 %) |
| Capas que pasan el filtro de actores | 3 de 13 | 11 de 24 | 5 de 10 |
| Mediana del peso del actor principal | 37,9 % | 23,6 % | 25,2 % |

Entre paréntesis, intervalo de Wilson del 95 %. El filtro es el de la auditoría y aquí
se aplica a 6.000 extractos, donde las capas pequeñas fluctúan. En el corpus
completo pasan 5 de 13 grupos abiertos y 8 de 10 temas del diccionario.

- **La categoría «derechos» falló.** Absorbe el 11,7 % de los extractos, y ninguna
  de sus 12 asignaciones en la muestra al azar fue correcta. Hay que redefinirla.
- **El corte importa.** Sin «derechos», la taxonomía acierta 21 de 31 con corte 0,5
  y 14 de 16 con 0,9. Con 0,9 encuentra 14 de los 33 asuntos, los mismos que los
  temas abiertos. Este ajuste se miró después, sobre la misma muestra.
- **El diccionario se equivoca por menciones.** Marca salud o pensiones por el cargo de
  un ministro o por el motivo de una pelea interna.

## Por qué la taxonomía

- Los nombres de las capas se fijan antes y permiten comparar períodos y países.
- La cobertura se regula con el corte, sin volver a ajustar grupos.
- Las capas no se ajustan con años futuros del corpus. Los temas abiertos sí
  usan 2014–2025, por lo que su uso temporal es retrospectivo. El
  clasificador se preentrenó con textos recientes, una dependencia menor que hay
  que declarar.

En contra, puede ocultar asuntos propios de Chile y depende de un modelo externo.

## Límites

- La lectura la hizo Claude, no una persona. Conocía las categorías y las reglas.
  No reemplaza a los dos lectores de A6 ni valida ninguna capa.
- Con 33 casos por fuente los intervalos son anchos y se superponen en parte.
- Los grupos abiertos aceptan hasta tres asuntos como correctos, lo que los favorece.
  La correspondencia entre grupos y asuntos se hizo leyendo solo sus términos.
- Los modelos entrenados con datos del Comparative Agendas Project exigen permiso
  y no se probaron. Podrían superar al clasificador usado.

## Después de la decisión

- La [versión 1](policy-layers.md) corrige «derechos», congela el corte y define la
  validación con dos lectores.
- Etiquetar el corpus completo solo tras validar. Los 6.000 extractos tomaron
  8,6 minutos, así que 312.752 tomarían unas 7,5 horas en la misma GPU.
- De A3 y A4, conservar una sola configuración abierta con sus cinco semillas.

## Reproducción

```bash
python -m scripts.compare_layer_sources label --size 6000
python -m scripts.compare_layer_sources measure
```

[Resumen](layer-sources.csv) · [Capas](layer-sources-groups.csv) · [Cortes](layer-sources-cuts.csv).
Las lecturas y su puntaje quedan en `results/layer_sources`, fuera de Git.

# Capas temáticas de Chile v5 · versión 1

Decisión de A9, 23 de diciembre de 2026. La taxonomía predefinida es la fuente principal
de capas. Los temas abiertos quedan como control de robustez y el diccionario como
diagnóstico. La [comparación](layer-sources.md) explica el motivo.

**Estado.** Congelada como `chile-policy-v1`, huella `e429937976f9bcc6`. Falta
validarla con lectores. No construir redes firmadas con ella hasta entonces.

## Definición

- 18 capas y dos categorías sin capa, política y otros. Las hipótesis, las
  fusiones y el corte están en [policy_layers.py](../../scripts/policy_layers.py).
- Un extracto recibe la categoría de mayor puntaje si alcanza 0,7. Si gana
  política, queda sin capa aunque también mencione un asunto.
- Una prueba falla si cambia la definición. Todo cambio exige otra versión.

Cambios frente a la comparación. «Derechos» se dividió en género y derechos
humanos. Se añadió una categoría para peleas personales y se fusionaron capas
muy pequeñas.

## Desarrollo

Las definiciones y la regla del corte se fijaron antes de puntuar: el corte más bajo
entre 0,5, 0,7, 0,8 y 0,9 con al menos 80 % de aciertos en la lectura al azar.

| Corte | Extractos con capa | Aciertos, al azar | Asuntos encontrados, de 33 | Aciertos, muestra dirigida |
|---|---:|---:|---:|---:|
| 0,5 | 33,7 % | 24/33 | 24 | 54/75 |
| **0,7** | **28,7 %** | **21/26** | **21** | **51/67** |
| 0,8 | 25,0 % | 21/24 | 21 | 45/59 |
| 0,9 | 19,2 % | 15/17 | 15 | 36/46 |

Son cifras optimistas. Las definiciones se corrigieron conociendo los errores en estos
mismos extractos, y la lectura la hizo Claude. En la muestra dirigida el acierto es
76 %, bajo la meta de 80 %. Solo la validación siguiente estima la precisión.

## Validación con dos lectores

`python -m scripts.review_policy_layers` creó 220 casos en
`data/interim/revision_capas_v1`, fuera de Git.

- 100 al azar, para medir lo que las capas omiten.
- 30 de cada capa central: pensiones, seguridad, salud y educación. Son las
  cuatro ya propuestas en la [nota del diccionario](chile-topics.md).
- Un extracto por artículo, sin textos repetidos. Se excluyeron los artículos leídos
  durante el desarrollo y los 5.000 documentos del piloto abierto.

Instrucciones para cada lector.

1. Trabajar solo. No abrir `clave.csv` ni el formulario del otro.
2. En `tema`, responder qué asunto motiva la relación entre los actores. El símbolo
   «…» marca el lugar de la cita. El cargo de una persona no basta.
3. Usar un valor de la lista: economia, trabajo, pensiones, social, salud, educacion,
   recursos, ambiente, transporte, seguridad, defensa, indigena, migracion, exterior,
   constitucion, estado, genero, ddhh, otro, politica, mixto o insuficiente.
   - `politica` si trata de campañas, partidos, cargos, acusaciones o peleas.
   - `otro` si hay un asunto fuera de la lista. Anotarlo en `nota`.
   - `mixto` si hay varios inseparables. `insuficiente` si falta contexto.
4. En `segundo_tema`, otro asunto posible, si lo hay. En `confianza`, alta, media o baja.

Calcular acuerdo y kappa antes de conciliar. Una capa se valida con al menos 24 de 30
aciertos tras la conciliación, según el protocolo A5. Mixto e insuficiente cuentan como fallos.
Las otras 14 capas necesitan su propia muestra antes de usarse.

## Alcance temporal

Las capas no se ajustan con el corpus, así que ningún año futuro entra en su
construcción. Las correcciones de la versión 1 sí se hicieron leyendo extractos de todo el
período, y el modelo se preentrenó con textos recientes. Declarar ambas cosas en los
análisis de continuidad.

## Reproducción

```bash
python -m scripts.compare_layer_sources label --size 6000
python -m scripts.policy_layers
python -m scripts.review_policy_layers
```

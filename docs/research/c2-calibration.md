# ¿Cuánto del cambio de C2 puede inducir la sola estimación?

**Resultado exploratorio** de [B3](https://github.com/bpalas/signed-networks-cleavages/issues/28),
sobre el [piloto de parejas nuevas](axis-continuity.md). Con un eje estable la
estimación también produce ventaja al actualizar, pero menor que la observada.
En Chile el acuerdo de bandos cae a 83 % en ambas transiciones. Bajo un eje
estable las simulaciones dan entre 93 % y 97 %. El exceso equivale a que entre
un 5 % y un 15 % de los actores cambie de lado. El método no distingue ese cambio
de bando de un cambio en qué relaciones cubre la prensa.

## Verificación del piloto

`checks` se detiene si falla alguno de los tres primeros controles.

| Control | Resultado |
|---|---|
| Un artículo en más de una ventana o capa | Ninguno entre 191.183 |
| Parejas guardadas sin orden, con presencia previa medida antes de agregar signos | Se cumple |
| Eje anterior idéntico al quitar todo registro posterior o reservado | Se cumple en las dos transiciones |
| Las ocho celdas de [axis-pairs.csv](axis-pairs.csv) | Se reproducen a seis decimales |
| Mismo texto republicado con otro identificador en otra ventana o capa | 56 artículos |

Un identificador no cruza particiones, pero su texto sí puede hacerlo. Al retirar
esos 56 artículos ningún acierto del eje cambia más de 0,15 puntos. La
comparación solo detecta cuerpos idénticos tras normalizar mayúsculas y espacios.
Las notas de agencia editadas siguen contando como artículos distintos.

### Cobertura por signo y tema

Parejas evaluables / total. Falta el pronóstico cuando algún actor tenía
menos de cinco vecinos en el entrenamiento anterior.

| Prueba | Tema | Pareja previa | Positivas | Negativas | Eje | Frecuencia |
|---|---|---|---:|---:|---:|---:|
| 2018–2021 | Previsión | Presente | 278 / 288 | 238 / 248 | 76,2 % | 58,9 % |
| 2018–2021 | Previsión | Ausente | 325 / 635 | 345 / 546 | 63,2 % | 57,7 % |
| 2018–2021 | Seguridad | Presente | 146 / 147 | 156 / 161 | 75,9 % | 57,5 % |
| 2018–2021 | Seguridad | Ausente | 128 / 231 | 198 / 270 | 73,0 % | 50,8 % |
| 2022–2025 | Previsión | Presente | 268 / 272 | 285 / 294 | 70,8 % | 59,2 % |
| 2022–2025 | Previsión | Ausente | 260 / 418 | 257 / 353 | 65,0 % | 55,6 % |
| 2022–2025 | Seguridad | Presente | 193 / 197 | 205 / 214 | 79,1 % | 59,2 % |
| 2022–2025 | Seguridad | Ausente | 214 / 331 | 211 / 310 | 74,1 % | 50,1 % |

Entre parejas ausentes se pierde más en las positivas (35–49 % sin pronóstico)
que en las negativas (27–37 %). El acierto balanceado corrige el peso de cada
signo entre las evaluables. No corrige la selección de cuáles lo son.

## Simulación con eje estable sobre las parejas observadas

Se conservan las parejas observadas en cada ventana y capa, y con ellas los
grados y la cobertura. Solo se simulan los signos. El eje plantado es el del
grafo conjunto de las dos ventanas. La probabilidad de signo positivo sigue un
modelo logístico con intercepto y señal por ventana y capa. Una variante añade
la propensión de cada actor. La señal se ajusta hasta que el acierto dentro del
entrenamiento y en cada tema reservado coincide con el observado. Las medias
simuladas quedan a 0,61 puntos o menos. Son 400 repeticiones por celda. El rango
combina las dos variantes, y p es el mayor de los dos valores unilaterales.

| Transición | Medida | Observado | Media con eje estable | p |
|---|---|---:|---:|---:|
| 2014 → 2018 | Acuerdo de bandos | 83,5 % | 92,6–94,2 % | 0,0025 |
| 2014 → 2018 | G previsión | 6,0 | 1,6–2,1 | 0,005 |
| 2014 → 2018 | G seguridad | 9,3 | 2,2–3,1 | 0,0025 |
| 2014 → 2018 | Mejora futura, previsión | 6,7 | 3,1–4,0 | 0,120 |
| 2014 → 2018 | Mejora futura, seguridad | 6,9 | 3,3–4,6 | 0,137 |
| 2018 → 2022 | Acuerdo de bandos | 83,0 % | 96,0–96,7 % | 0,0025 |
| 2018 → 2022 | G previsión | 9,8 | 0,8–1,1 | 0,0025 |
| 2018 → 2022 | G seguridad | 7,0 | 1,1–1,3 | 0,0025 |
| 2018 → 2022 | Mejora futura, previsión | 6,0 | 0,9–1,1 | 0,007 |
| 2018 → 2022 | Mejora futura, seguridad | 7,1 | 1,7–2,1 | 0,015 |

G es la pérdida media al intercambiar ejes, en puntos. La mejora futura es la
diferencia entre el eje actual y el anterior en la ventana posterior, la cifra
que se lee en [Chile v5](chile-v5.md#continuidad-temporal). El menor p posible
es 0,0025. Los valores p carecen de ajuste
por multiplicidad.

**En la primera transición la mejora futura por sí sola es compatible con un
eje estable.** La primera ventana tiene menos datos y estima peor el eje, así que
actualizar ayuda aunque nada haya cambiado. G y el acuerdo sí exceden lo esperado.

### ¿Qué magnitud de cambio reproduce lo observado?

Al cambiar de lado una fracción al azar de actores, el acuerdo medio simulado
(rango de las dos variantes) queda así.

| Actores que cambian | 2014 → 2018 | 2018 → 2022 |
|---:|---:|---:|
| 0 % | 92,6–94,2 % | 96,0–96,7 % |
| 5 % | 88,2–89,9 % | 91,4–91,9 % |
| 10 % | 84,0–85,4 % | 86,8–87,2 % |
| 15 % | 79,9–81,0 % | 82,4–82,7 % |
| 20 % | 75,7–76,7 % | 77,6–78,1 % |
| Observado | 83,5 % | 83,0 % |

El acuerdo apunta a cerca de 10 % y 15 %. G apunta a menos, entre 5 % y 10 %.
Un cambio uniforme al azar no reproduce ambas medidas a la vez.

## Contraste sin modelo · mitades de semanas

Es la prueba que proponía el piloto, salvo por la fuente, que el corpus no
registra. Repartimos semanas completas al azar en dos mitades dentro de cada
ventana y estimamos un eje en cada una, 200 veces. Comparamos mitades de la
misma ventana con mitades de ventanas consecutivas, a igual cobertura.
Entre paréntesis, percentiles 2,5 y 97,5 entre particiones.

| Comparación | Acuerdo | Esperado si es estable | G previsión | G seguridad |
|---|---:|---:|---:|---:|
| Dentro de 2014–2017 | 88,5 % (84,8–91,6) | | 0,2 | 0,6 |
| Dentro de 2018–2021 | 87,2 % (84,8–89,8) | | 0,3 | 0,5 |
| Dentro de 2022–2025 | 90,5 % (88,2–92,4) | | 0,0 | 0,2 |
| 2014 → 2018 | 82,6 % (80,7–84,4) | 87,8 % | 5,2 (3,5–7,2) | 7,6 (5,4–9,8) |
| 2018 → 2022 | 80,6 % (79,2–82,0) | 88,8 % | 11,3 (10,3–12,5) | 9,0 (7,6–10,6) |

El acuerdo esperado supone errores independientes entre mitades y es
$\tfrac12(1+\sqrt{r_0 r_1})$, con $r=2A-1$ dentro de cada ventana. Las dos mitades
comparten parejas y campañas, por lo que ese valor puede ser optimista. Los
intervalos describen la variación entre particiones de los mismos datos y no
son intervalos de confianza.

## Decisión y límites

- La pregunta de C2 sigue abierta, pero el error de estimación queda como
  explicación insuficiente del descenso de acuerdo y de G en ambas transiciones.
- No usar la mejora futura como evidencia de cambio. Usar G y el acuerdo junto
  con su referencia bajo eje estable.
- El rechazo se refiere a un eje único, estable, con signos independientes por
  pareja y ventana. También puede fallar porque existan ejes adicionales cuyo peso
  varía con la agenda, o porque cambien las parejas cubiertas. Ninguna simulación
  cubre esas dos explicaciones.
- Los temas provienen de titulares y faltan la auditoría de signos y actores.
  Las ventanas ya se habían explorado. Es desarrollo de método y no confirmación.
- Siguiente paso. Fijar estas dos medidas y su referencia antes de abrir los
  temas revisados del frente A, y añadir a la simulación un segundo eje estable
  cuyo peso cambie entre ventanas.

## Reproducción

Datos en la revisión `61fd0ca` de [Chile v5](chile-v5.md), 2014–2025. Se excluyen
titulares vacíos o ambiguos, relaciones neutras y actores fuera del padrón.
Semillas 0–399 en la simulación y 0–199 en las mitades.

```bash
export OPENBLAS_NUM_THREADS=1
python -m scripts.c2_calibration checks > docs/research/c2-checks.csv
python -m scripts.c2_calibration split --reps 200 > docs/research/c2-split.csv
python -m scripts.c2_calibration simulate --reps 400 > docs/research/c2-calibration.csv
python -m pytest tests/test_c2_calibration.py
```

Los CSV ([controles](c2-checks.csv), [mitades](c2-split.csv),
[simulación](c2-calibration.csv)) solo contienen agregados.

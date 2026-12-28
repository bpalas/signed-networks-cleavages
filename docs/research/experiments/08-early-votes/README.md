# 08 · ¿Cuándo se sabe qué división activa un asunto nuevo?

> **Resultado.** En el Parlamento Europeo, 10 votos al azar de unos 565 distinguen bien si un asunto nuevo
> corta el eje principal: AUC 0,90 (0,87 a 0,93). Se confirmó en una legislatura reservada, con las
> reglas fijadas antes. El texto del asunto casi no ayuda. Saber el grupo político de cada persona
> detecta el corte igual de bien que los ejes estimados.

Las partes 1 a 3 son **exploratorias**, con votos públicos de la ONU (1990–2019) y del Parlamento Europeo
(2021–abril de 2024). La segunda se diseñó después de ver la primera. La parte 4 es la **confirmación**.

## 1 · ¿Basta el texto?

Se aprenden seis ejes de los votos anteriores y una regresión que va del texto a los ejes. Se mide el
AUC de acuerdo entre parejas dentro de cada votación nueva. La referencia usa los mismos ejes sin texto.

| Votaciones | ONU | Parlamento Europeo |
|---|---:|---:|
| Todas | +5,0 puntos (3,8 a 6,1) | +3,1 (2,1 a 3,8) |
| Sin un texto parecido en el entrenamiento | +0,1 (−0,7 a 0,8) | +0,9 (0,2 a 1,6) |
| Con el tema entero fuera del entrenamiento | −1,6 (−2,4 a −1,0) | +0,1 (−0,7 a 1,0) |

La ganancia viene de asuntos que se repiten. Con textos barajados desaparece. Al situar cada votación
con la mitad de sus votos, la otra mitad se predice entre 4 y 10 puntos mejor en los textos nuevos: hay
señal, pero el texto no la da.

## 2 · ¿Cuántos votos hacen falta?

Solo votaciones sin un texto parecido antes. Se revelan unos votos y se evalúa con otras personas. Un
asunto **corta el eje** si el eje principal explica menos de una cuarta parte de su votación.

Parlamento Europeo, 381 votaciones:

| Votos conocidos | Parejas, AUC | ¿Corta el eje? Al azar | ¿Corta el eje? Elegidos |
|---:|---:|---:|---:|
| 0 | 0,76 | 0,38 | 0,38 |
| 5 | 0,80 | 0,76 | 0,80 |
| 10 | 0,83 | 0,84 | 0,90 |
| 20 | 0,85 | 0,88 | 0,94 |
| 40 | 0,87 | 0,93 | 0,95 |

La columna de parejas usa votos al azar. «Elegidos» son los que más reducen la duda sobre los ejes, sin
mirar cómo votan. Ayudan a detectar el corte, no a predecir parejas.

## 3 · Comprobaciones, añadidas después

- **No es solo casi unanimidad en Europa.** Con al menos 20 % de minoría, 10 votos dan 0,89 y 0,91 (130
  votaciones). Con 30 % baja a 0,81 y 0,78 (51).
- **En la ONU no se puede afirmar.** Da 0,90 y 0,95 con 10 votos, pero lo que corta el eje son casi
  siempre votaciones casi unánimes. Con 20 % de minoría no quedan casos suficientes.
- **El grupo político explica la detección.** Con los mismos 10 votos, los ejes predicen los acuerdos entre
  parejas 3,8 puntos mejor (2,9 a 4,7) que un modelo que solo conoce el grupo. Para detectar el corte
  empatan: 0,84 y 0,85 en el [ensayo previo](rehearse-tests.csv) de la confirmación.

## 4 · Confirmación

[Protocolo](protocol.md) y [sello](protocol-seal.json) escritos antes de abrir los votos. Legislatura
iniciada en julio de 2024, con pronósticos de mayo de 2025 a diciembre de 2026: 212 votaciones nuevas, 65
cortan el eje. **Se cumplen las tres condiciones.**

| Con 10 votos al azar | Ensayo previo, 2020–2024 | Reserva, 2025–2026 | Exigido |
|---|---:|---:|---|
| Detectar el corte, AUC | 0,84 (0,82 a 0,87) | **0,90 (0,87 a 0,93)** | límite inferior > 0,75 |
| En votaciones divididas (106 en la reserva) | 0,87 (0,84 a 0,91) | **0,93 (0,89 a 0,97)** | límite inferior > 0,75 |
| Ventaja sobre mirar la unanimidad | 0,24 (0,21 a 0,29) | **0,42 (0,37 a 0,47)** | mayor que cero |

Secundarios, sin corrección:

- Elegir a quién mirar suma 4,1 puntos (2,1 a 6,8) y llega a 0,94. En votaciones divididas la diferencia no
  es clara: 2,1 (−0,7 a 4,4).
- Los ejes predicen parejas 1,5 puntos mejor que el grupo político (0,6 a 2,3). En el ensayo previo eran 4,0.

Como se esperaba, los ejes no detectan el corte mejor que el grupo: 1,0 punto (−0,7 a 2,6).

La unanimidad se orientó según el ensayo previo y en la reserva queda en 0,48, igual que el azar. Aun
invertida quedaría lejos de los ejes. En votaciones divididas llega a 0,60.

## Límites

- Los asuntos con varios temas quedan fuera, y también las votaciones con menos de 5 % de minoría.
- Solo se probó un modelo de texto pequeño con regresión lineal. Otro podría hacerlo mejor.
- Los intervalos remuestrean bloques de año y tema. No recogen la elección de seis ejes.
- Los votos se revelan todos a la vez. No es una alerta en tiempo real.
- La confirmación es en la misma institución. No dice si ocurre en otras.
- Un asunto que corta el eje no forma por eso un clivaje nuevo. Faltaría ver si esa división se repite.

## Reproducción

```bash
python -m scripts.text_axis prepare
.venv-clustering/bin/python -m scripts.text_axis embed   # GPU. PYTHONPATH=.:python
python -m scripts.text_axis run                          # poco más de un minuto
python -m scripts.early_votes un
python -m scripts.early_votes ep
python -m scripts.early_checks
python -m scripts.early_confirm rehearse                # unos 20 segundos
python -m scripts.early_confirm confirm                 # solo si no existe confirm-tests.csv
```

[Texto, ONU](un-text.csv) · [Texto, Europa](ep-text.csv) · [Votos, ONU](un-early.csv) ·
[Votos, Europa](ep-early.csv) · [Votaciones divididas](early-divided.csv) · [Grupo](early-groups.csv) ·
[Confirmación](confirm-tests.csv) y su [curva](confirm-curve.csv) · [Ensayo previo](rehearse-tests.csv)

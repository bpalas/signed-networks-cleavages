# Calibración de la prueba de transferencia con las máscaras reales

Diseño del 28 de diciembre de 2026, escrito antes de correr las simulaciones. Los
votos reales de la [Corte](../studies/scotus/README.md) y la
[ONU](../studies/un/README.md) ya se conocen. No se abren reservas.

## Qué se pregunta

La regla G3 declara transferencia si el eje supera al nulo de márgenes fijos en dos
asuntos futuros, con Holm sobre todos los pares. ¿Cuántas veces lo declara cuando
no hay una misma división que persista? ¿Y cuántas la detecta cuando sí la hay?

El nulo baraja votos. Contrasta que los votos sean independientes dados los totales
por actor y por decisión. **No contrasta que los bandos nuevos sean los antiguos.**
Con nueve jueces, dos repartos sin relación pueden parecerse por azar.

## Simulación

Se conservan quién votó, el tema, la fecha y la proporción de sí en cada decisión.
El log-odds del voto suma la propensión del actor, la decisión y *s* por el producto
del bando del actor y el lado de la decisión.

| Escenario | Bandos | ¿Debe declararse? |
|---|---|---|
| Sin bandos | ninguno | No |
| Intensidad variable | ninguno, la propensión pesa distinto en cada decisión | No |
| Bandos que cambian | se sortean de nuevo en cada período | No |
| Dos ejes | tres temas en cada eje, ambos estables | No, en pares de ejes distintos |
| Eje estable | los mismos en todo tema y período | Sí |

*s* se calibra para que el eje estable reproduzca el exceso medio observado. También
se prueba con la mitad.

## Reglas que se comparan

1. **Actual.** Mayor p de los dos asuntos, Holm sobre los pares y ambos excesos positivos.
2. **Etiquetas.** Un contraste por origen. Se reasignan al azar los actores a los
   bandos pronosticados y se recalcula el exceso medio, descontados los márgenes.
   Holm sobre los orígenes.
3. **Combinada.** El par pasa la regla 1 y su origen pasa la 2.

**Lectura.** Una regla controla el error si declara algo en no más del 5 % de las
simulaciones de cada escenario falso, salvo error de simulación. Tiene potencia
suficiente si detecta el eje estable en al menos el 80 %.

## Cambios después de la primera corrida

La primera corrida mostró cifras de la Corte y se descartó. Hubo divisiones por
cero, compatibles con empates entre números aleatorios de 32 bits que rompían los
márgenes. No se comprobó la causa directamente. Con 64 bits y una verificación de
márgenes no volvieron a aparecer. También se ajustó el tamaño de los bandos al de
los pronósticos reales (4 de 9 jueces, un tercio de los países).

## Resultado

Porcentaje de simulaciones con **al menos un** par (u origen) declarado. En "dos
ejes" las reglas actual y combinada cuentan solo pares de ejes distintos.

| Corte, 100 simulaciones por celda | *s* | Actual | Etiquetas | Combinada |
|---|---:|---:|---:|---:|
| Sin bandos | 0 | 0 % | 5 % | 0 % |
| Intensidad variable | 0 | 0 % | 12 % | 0 % |
| Bandos que cambian | 1,26 / 2,51 | 9 % / **26 %** | 5 % / 5 % | 5 % / 4 % |
| Dos ejes | 1,26 / 2,51 | 18 % / **69 %** | no aplica | 17 % / **38 %** |
| Eje estable (potencia) | 1,26 / 2,51 | 99 % / 100 % | 100 % / 100 % | 99 % / 100 % |

| ONU, 40 simulaciones por celda | *s* | Actual | Etiquetas | Combinada |
|---|---:|---:|---:|---:|
| Sin bandos | 0 | 0 % | **45 %** | 0 % |
| Intensidad variable | 0 | 0 % | **50 %** | 0 % |
| Bandos que cambian | 4 / 8 | 0 % / 0 % | 38 % / 38 % | 0 % / 0 % |
| Dos ejes | 4 / 8 | 2,5 % / 2,5 % | no aplica | 2,5 % / 2,5 % |
| Eje estable (potencia) | 4 / 8 | 93 % / 95 % | 100 % / 100 % | 93 % / 95 % |

**Corte: la regla actual no controla el error.** Descarta bien la ausencia de bandos,
pero declara transferencia en 26 % de los casos en que los bandos cambiaron. Exigir
además la regla de etiquetas lo baja a 4 %, sin perder potencia. Ninguna regla
distingue un eje de dos.

**ONU: no se vieron falsos positivos relevantes, pero casi ningún par es decidible.**
Con un eje estable pasa cerca del 5,5 % de los pares, unos 3 de 60, y solo el 43 %
admite contraste. Con 0 de 40, el error real aún podría llegar al 9 %. La regla de
etiquetas no sirve aquí: da positivo en 45 % de los casos sin bandos.

## Cómo quedan los resultados publicados

- **Corte.** Pasan los 30 pares y la regla combinada (p de etiquetas 0,004 en ambos orígenes).
  Que pasen los 15 pares de algún origen ocurre en el 7 % de las simulaciones con
  bandos que cambian, en el 7 % con dos ejes y en el 97 % con un eje estable. Esta
  lectura es posterior a los datos. Apoya la persistencia sin excluir dos ejes.
- **ONU.** Dos pares de 60 es lo que se espera con un eje estable. Los otros 58 no
  son evidencia en contra: la prueba casi nunca puede decidir.

## Límites

- En la ONU la simulación alcanza un exceso de 0,020 frente a 0,040 observado. La
  calibración no se logró y su potencia es orientativa.
- Los errores de simulación son amplios: 4 de 100 es compatible con 1 % a 10 %.
- Los bandos simulados son independientes de la propensión. No se probaron cambios
  graduales, recambio de actores ni bloques de países.

## Propuesta

1. En la Corte, usar la regla combinada y escribir "los mismos bandos persisten",
   sin afirmar que haya un único eje.
2. En la ONU, conservar la regla actual e informar siempre la fracción decidible.
3. Diseñar un contraste de un eje frente a dos antes de abrir reservas.

## Reproducción

```bash
PYTHONPATH=python:. python scripts/studies/transfer_calibration.py scotus docs/studies/calibration --reps 100 --workers 4 --grid 1 2 3 4
PYTHONPATH=python:. python scripts/studies/transfer_calibration.py un docs/studies/calibration --reps 40 --workers 6 --grid 2 4 8
```

Tardaron 3 y 11 minutos. Tablas: [Corte](../studies/calibration/scotus.csv) y
[ONU](../studies/calibration/un.csv).

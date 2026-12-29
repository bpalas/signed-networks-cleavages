# Calibración de la prueba de transferencia con las máscaras reales

**Estado tras la revisión.** Se conserva el estudio histórico y su código de reproducción. Sus porcentajes describen ese generador y ese muestreo. No usarlos como estimación calibrada del error de identidad. La [comparación de los dos estudios](priorities.md) y la [auditoría emparejada](../studies/calibration/turn-audit.csv) actualizan la lectura.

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

Se conservan quién votó, el tema y la fecha. La proporción de sí es un objetivo de esperanza por decisión, con recorte de los extremos. Los márgenes realizados varían.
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
márgenes no volvieron a aparecer. El tamaño del grupo se fijó como proporción global. En la Corte se sortearon 6 de 13 jueces históricos. Esto permite tamaños distintos dentro de los paneles de nueve.

## Resultado histórico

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

**Corte. La regla no establece identidad de bandos.** Descarta bien la ausencia de bandos,
pero declara transferencia en 26 % de los casos en que los bandos cambiaron. Exigir
además la regla de etiquetas lo baja a 4 %, sin perder potencia. Ninguna regla
distingue un eje de dos.

**ONU. La baja movilidad y la falta de ajuste del generador limitan la interpretación.**
Con un eje estable pasa cerca del 5,5 % de los pares, unos 3 de 60, y solo el 43 %
admite contraste. Con 0 de 40, el error real aún podría llegar al 9 %. La regla de
etiquetas no sirve aquí: da positivo en 45 % de los casos sin bandos.

## Cómo quedan los resultados publicados

- **Corte.** Pasan los 30 pares y la regla combinada (p de etiquetas 0,004 en ambos orígenes).
  Que pasen los 15 pares de algún origen ocurre en el 7 % de las simulaciones con
  bandos que cambian, en el 7 % con dos ejes y en el 97 % con un eje estable. Esta
  lectura es posterior a los datos. Apoya la persistencia sin excluir dos ejes.
- **ONU.** No se alcanzó el exceso observado. Los dos aciertos conjuntos no identifican un eje estable. En el [piloto 12](../studies/un/README.md) solo 8 de 60 pares permiten el contraste en ambos asuntos.

## Límites

- En la ONU la simulación alcanza un exceso de 0,020 frente a 0,040 observado. La
  calibración no se logró y su potencia es orientativa.
- Los errores de simulación son amplios: 4 de 100 es compatible con 1 % a 10 %.
- Los bandos simulados son independientes de la propensión. No se probaron cambios
  graduales, recambio de actores ni bloques de países.

## Revisión posterior

- **Giro.** El sorteo libre puede dejar a muchos actores juntos por azar. El [estudio 13](identification.md) exige casi ortogonalidad. Un éxito al predecir votos y un error al identificar la persistencia pueden ocurrir a la vez. La combinación de reglas sigue sin separar adecuadamente dos ejes.
- **Fechas.** El generador original añadió los años de inicio a los extremos inclusivos, dividiendo los quinquenios de la ONU en diez grupos en total. La versión predeterminada usa los seis quinquenios completos.
- **Nulo.** En la ejecución histórica las réplicas compartían una secuencia nueva de pares de columnas. Esa secuencia no era el recorrido inverso hacia la tabla intermedia. El [contraejemplo](../../tests/test_transfer_calibration.py) ilustra por qué se pierde la garantía de intercambio. Ahora todas las réplicas siguen en orden inverso la secuencia usada para alcanzar la tabla intermedia, con sorteos independientes. Se retira además el filtro adaptativo previo de 60 tablas.
- **Repetición emparejada.** Se conservó el generador histórico de los giros judiciales con intensidad 2,511289 y semillas 22000–22099. Cambiaron únicamente el recorrido del nulo y el filtro. Se pasó de 26 a 25 familias con al menos una declaración y de 155 a 151 pares sobre 3.000. En ambas versiones todas las declaraciones provienen de los 43 orígenes con semejanza cuadrática superior a 0,25. Los demás escenarios, incluida la simulación de la ONU, siguen pendientes de repetición con el método corregido.

## Reproducción

Auditoría posterior sobre los dos paneles de la Corte ya conocidos.

```bash
PYTHONPATH=python:. OPENBLAS_NUM_THREADS=1 .venv/bin/python scripts/studies/turn_audit.py results/turn-audit
```

Para las tablas históricas de la PR 59 se usa el modo explícito de reproducción.


```bash
PYTHONPATH=python:. python scripts/studies/transfer_calibration.py scotus results/calibration-legacy --legacy --reps 100 --workers 4 --grid 1 2 3 4
PYTHONPATH=python:. python scripts/studies/transfer_calibration.py un results/calibration-legacy --legacy --reps 40 --workers 6 --grid 2 4 8
```

Tardaron 3 y 11 minutos. Tablas: [Corte](../studies/calibration/scotus.csv) y
[ONU](../studies/calibration/un.csv).

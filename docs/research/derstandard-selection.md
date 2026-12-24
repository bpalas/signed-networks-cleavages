# DerStandard · ¿Se pueden elegir de antemano los asuntos con 70 % en ambos signos?

## Plan fijado antes de calcular la selección

Escrito el 24 de diciembre de 2026. En [la réplica](derstandard-subjects.md), 24 de 243 casos
llegan al 70 % de precisión en acuerdos y conflictos inéditos, pero se identificaron mirando la
prueba. Aquí se eligen solo con el semestre de entrenamiento.

**Qué se conoce ya.** Los resultados de los 243 casos de 2013–2021. La regla principal no ajusta
nada con ellos, pero se diseñó después de verlos. Las ventanas 2021 S2 → 2022 S1 y
2022 S1 → 2022 S2 no se han calculado con este método. De 2022 sí se conoce el resultado de la
guerra y de cuatro asuntos más con [otro diseño](derstandard-war.md).

**Ensayo interno.** En el semestre de entrenamiento se ordenan los artículos del asunto por fecha
y se cortan en dos tercios de sus votos. Se aprenden los bandos en la primera parte (hasta 50.000
votos) y se mide la precisión en la segunda, en parejas sin comentario político común en
artículos anteriores al corte.

**Regla principal.** Se elige un caso si en el ensayo interno ambos signos llegan al 70 % con
al menos 100 parejas. La predicción final usa los bandos del semestre completo, como en la réplica.

**Regla calibrada (secundaria).** Para cada signo, regresión lineal de la precisión final sobre
la precisión interna y la frecuencia interna de conflicto, solo con ventanas anteriores, ya
terminadas, y al menos 50 casos previos. Se elige si ambas predicciones llegan al 70 %.

**Medida.** Precisión conjunta de cada signo: aciertos sumados entre predicciones sumadas de todos
los casos elegidos. Intervalo del 95 % remuestreando asuntos completos.

**Decisión en 2013–2021.** Se *logra* si hay al menos cinco casos de tres asuntos y las dos precisiones
conjuntas llegan al 70 %. Es *sólido* si además los dos intervalos quedan por encima del 70 %.
Las dos ventanas de 2022 se informan aparte con el mismo criterio de 70 %, sin exigir mínimos.

**Siempre se informa** el azar en las mismas parejas, los bandos generales, cuántos elegidos
cumplen por separado y cuántos casos buenos se pierden.

## Resultado

**La regla principal no se cumple, por un punto.** Los asuntos elegidos de antemano alcanzan 89,9 % en
acuerdos y **69,0 % en conflictos**. La regla calibrada sí llega (70,9 %), pero con solo seis
casos y un intervalo que baja del 70 %. En 2022 solo se elige un caso, y falla en conflictos.

Precisión conjunta en parejas inéditas, 2013–2021 (IC 95 %):

| Selección | Casos (asuntos) | Acuerdos | Conflictos | Azar: acuerdos / conflictos | Cumplen por separado |
|---|---:|---:|---:|---:|---:|
| Todos | 243 (63) | 88,2 % (86,2–90,1) | 47,2 % (42,3–51,5) | 70,4 / 29,6 % | 24 |
| **Regla principal** | **33 (18)** | **89,9 % (87,9–91,6)** | **69,0 % (66,0–71,5)** | 58,5 / 41,5 % | 15 |
| Regla calibrada | 6 (5) | 90,2 % (88,2–92,8) | 70,9 % (66,4–77,7) | 51,6 / 48,4 % | 4 |

En los 33 casos de la regla principal, los bandos generales logran 70,6 % en acuerdos y 51,6 % en
conflictos.

- **La selección sí informa.** 15 de los 33 elegidos cumplen el 70 % en ambos signos (45 %), frente a
  9 de los 210 descartados (4 %). Los 33 superan al azar en conflictos y todos pasan del 70 % en
  acuerdos.
- La precisión de conflictos del ensayo y la final tienen una correlación de Spearman de 0,81.
- **El ensayo es optimista.** En los elegidos, la precisión de conflictos cae de media 8,2 puntos
  entre el ensayo y el semestre siguiente. La de acuerdos cae 0,6.
- Parte de la mejora viene de elegir asuntos con más conflicto: el azar sube de 29,6 a 41,5 %.
- La cobertura es baja: el 12 % de las parejas inéditas evaluadas.

### Ventanas de 2022

| Selección | Casos | Acuerdos | Conflictos | Azar: acuerdos / conflictos |
|---|---:|---:|---:|---:|
| Todos | 24 | 82,6 % (77,0–87,3) | 40,2 % (33,4–47,4) | 70,1 / 29,9 % |
| Ambas reglas | 1 | 93,1 % | 50,0 % | 75,0 / 25,0 % |

El único elegido es Rusia en 2021 S2 → 2022 S1, con 555 parejas. El periodo de prueba incluye el
comienzo de la invasión. La etiqueta `ukraine` en 2022 S1 → S2 no se elige: 56,8 % en el ensayo
y 56,8 % al final. Ningún caso de 2022 llega al 70 % en ambos signos, así que la regla no pierde
ninguno, pero **2022 no confirma que se pueda alcanzar el objetivo**.

## Lectura

Se puede saber de antemano en qué asuntos la predicción será mucho mejor, no garantizar el 70 %
en conflictos. Subir el umbral hasta que pase sería ajustar con la prueba y no se ha hecho.

**Límites.** Los asuntos elegibles requieren cobertura suficiente en el semestre de prueba (número
de comentarios y artículos), algo que no se sabría de antemano. La regla se diseñó tras ver
2013–2021. Inédita significa sin comentario político común en el entrenamiento. Los intervalos
remuestrean asuntos, no personas.

Tablas: [casos](derstandard-selection.csv) y [resumen](derstandard-selection-summary.csv).

```bash
.venv/bin/python -m scripts.derstandard_selection --data data/interim/derstandard --workers 2
```

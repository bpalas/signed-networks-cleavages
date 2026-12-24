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

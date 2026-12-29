# Registro de afirmaciones y pruebas

El [artículo principal](../spec.md) separa la medición del clivaje de las consecuencias predictivas. La nomenclatura G evita reutilizar los identificadores K, H y C de las propuestas previas.

| ID | Afirmación | Evidencia y estado | Qué cambiaría la conclusión |
|---|---|---|---|
| G1 | La geometría distingue una rotación colectiva de una pérdida de alineación en el ejemplo ideal. | [Pruebas algebraicas y sintéticas](../../tests/test_cleavage_pilot.py). Verificada en estos casos. | La identidad no identifica por sí sola cambios de membresía. Medir calibración con datos faltantes y ejes oblicuos. |
| G2 | Una misma división antagónica persiste y organiza varios asuntos. | [Criterios](../research/cleavage.md), [memoria](../research/structural-memory/README.md). Parcial. | Si volumen, tasas o mezcla de ejes estables reproducen el resultado, limitar la conclusión a semejanza relacional. |
| G3 | Un eje estimado sin dos asuntos pronostica coincidencias en ambos más adelante. | [Corte Suprema](../studies/scotus/README.md) y [ONU](../studies/un/README.md). En la ONU dos cortes de un mismo par pasan Holm y solo uno supera también las tasas en ambos destinos. Exploratoria y localizada. La [calibración](calibration.md) muestra que en la Corte la regla da 26 % de falsos positivos si los bandos cambian y no distingue uno de dos ejes. | La transferencia desaparece frente al nulo condicional o se concentra en un único asunto. Informar también el rival de tasas. |
| G4 | La geometría y la memoria históricas anticipan dónde transferirá mejor el eje, más allá de intensidad y frecuencias. | [Piloto 11](../studies/scotus/README.md). La regla simple de producto no obtiene el orden positivo esperado. En la [ONU](../studies/un/reliability.svg) la media histórica logra menor error en los tres cortes. Sin apoyo para una ventaja general. | Si añadir estas variables no reduce el error fuera de muestra, abandonar la pretensión incremental. |
| G5 | Las divisiones se anclan en colectivos externos. | [B10, PR 53](https://github.com/bpalas/signed-networks-cleavages/pull/53). Exploratoria. | Reasignación condicionada por actividad, cobertura selectiva y cambios de militancia. Una coalición que reproduce el eje puede dejar ganancia predictiva nula. |
| G6 | La transferencia solo se puede identificar con ciertos márgenes y a partir de cierta fuerza. | [Estudio 13](../studies/identification/README.md). Potencia del 98 % en la Corte con una división fuerte, 0 % en la ONU y 37 % en Europa. Simulada, un solo modelo. | Que otra regla con el mismo error alcance el 80 % en la ONU o en Europa, o que los votos encadenados cambien las cifras. |
| Límite | El eje global vence a lo local a distancia. | [09 en PR 51](https://github.com/bpalas/signed-networks-cleavages/tree/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/09-reach) no cumplió sus reglas. El [contraste chileno](../research/predictive-memory.md) quedó sin soporte completo. | Conservar ambos veredictos. Los diez votos del 08 responden a otra pregunta porque ya se revelaron votos del asunto. |

## Próxima prueba antes de abrir datos nuevos

**Desarrollo terminado.** El [piloto 12](un-pilot.md) cubrió los cuatro orígenes de 1990–2019, las 60 exclusiones, el bloqueo de familias, la retirada de capas y la igualación de volumen. En [65 de 120 evaluaciones por destino](../studies/un/README.md) solo existe una tabla compatible con los márgenes. En otras cinco falta contraste de signos. Un acierto alto puede coexistir con evidencia condicional indeterminada.

**Control de identificación, terminado.** El [estudio 13](../studies/identification/README.md) simuló divisiones conocidas con las máscaras reales. Solo la Corte cumple los límites de error y potencia. Los dos pares de la ONU que pasaron no deben usarse como evidencia principal.

**Definición, evaluada.** El [estudio 14](../studies/definition/README.md) mide si dos temas o períodos comparten división. Funciona en la Corte. En la ONU solo entre períodos.

**Siguiente paso.** Fijar la regla de alcance y tratar votaciones encadenadas. Después, sellar un protocolo para la Corte de 1946–1994 y abrirla una sola vez.

**G4.** El análisis temporal no justifica afirmar que la memoria mejora la predicción en general. Cualquier réplica debe evaluar orígenes completos, comparar con la media histórica y ajustar solo con resultados conocidos al corte. Hacen falta bloques suficientes para estimar incertidumbre por tiempo y actores con reajuste.

**Controles de identificación.** Simular ejes estables, giros, pesos cambiantes, fragmentación, ruido y recambio. Conservar tamaños, máscaras y actividad. Comparar el espacio histórico congelado con el reestimado en datos separados. Calibrar el [contraste de orden cuatro](../research/structural-memory/README.md) con ejes oblicuos y sustitución ortogonal antes de interpretar mecanismos.

**Confirmación pendiente.** Definir fuente, horizonte, unidad de bloqueo, cobertura, potencia, tamaño mínimo de efecto, hipótesis primaria y multiplicidad antes de mirar nuevos resultados. Congelar código y diseño juntos. Anotar cualquier apertura, incluso fallida. La Cámara de EE. UU. está destinada al [protocolo 10](https://github.com/bpalas/signed-networks-cleavages/blob/33fb2e41a08d835debee2ba809c1c6bb9b103db6/docs/research/experiments/10-divides/protocol.md). No reutilizarla automáticamente para G4. El Senado 101–114 y la ONU anterior a 1980 siguen fuera del piloto. El DF4 ya usó las redes agregadas de ese Senado hasta el congreso 110, donde solo queda sin ver la [transferencia entre temas](../research/senate-topics.md). El foro en 2022 y la legislatura europea usada en el 08 ya fueron examinados.

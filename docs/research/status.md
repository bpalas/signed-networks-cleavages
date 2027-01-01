# Estado de la investigación

**Prioridad del artículo principal.** Comprobar la identidad de los bandos
ante recambios parciales. La [revisión de las tres contribuciones](../paper/priorities.md)
reúne la definición, las calibraciones y los límites de la transferencia.
En el [estudio 13](../studies/identification/README.md) la Corte tiene alta
potencia frente a giros casi ortogonales con señal fuerte. El [giro libre](../paper/calibration.md)
puede conservar parecido por azar. En el [estudio 14](../studies/definition/README.md)
queda por validar el antagonismo de la partición y el alcance conjunto.

**Estudio 15A.** La [regla estricta](../paper/mathematical-properties.md)
ya tiene un [control sintético reproducible](../studies/cleavage/README.md).
Su garantía determinista se refiere a una partición fija en un panel completo.

**Decisión.** Tras los [estudios 15B, 15C y 16](../studies/turnover/README.md), medir por separado recambio e incertidumbre de la partición.
Mantener cerradas las reservas. Ver [especificación](../spec.md) y [criterios de avance](../paper/claims.md).

**Pregunta del manuscrito.** [¿Cuándo una división política
constituye un clivaje?](cleavage.md) El objetivo es distinguir intensidad,
identidad de los bandos, alcance temático y continuidad. El [contraste de
aporte incremental](predictive-memory.md) es una prueba adicional. El informe
paralelo del experimento 09 señala que su hipótesis de alcance no superó las
reglas originales. Conservar ese resultado al cambiar el foco.

**[Segundo artículo · Chile v5](../paper/text-and-data.md).** Determinar si los temas extraídos del texto
permiten evaluar un eje común entre capas (C1) y seguirlo en el tiempo (C2).
El próximo entregable es una tabla de temas candidatos con su interpretación,
cobertura temporal y actores compartidos. La decisión de conservar un tema
debe quedar registrada antes de examinar cuánto predice el eje.

## Resultados exploratorios

El [registro de experimentos 01–05](experiments/README.md) reúne protocolos,
código, muestras y límites. En la red pública de la tesis, el eje supera las
tasas individuales en [cinco de seis pruebas temporales](c2-pilot.md).
Al [comparar exactamente las mismas parejas](c2-matched.md), actualizar el
eje amplía la cobertura total pero no garantiza mayor acierto.

La [transferencia temática](experiments/03.md) supera la media aleatorizada
en los tres periodos. Al [fijar el panel elegible](experiments/04.md)
quedan cuatro cruces y solo dos bloques superan el criterio exploratorio.
Al [igualar el volumen de entrenamiento](experiments/04-noise.md), la ventaja
de 2018–21 frente a 2014–17 baja de 7,9 a 3,3 puntos. No se ha establecido
un cambio estructural.

En la [ONU y el Parlamento Europeo](experiments/05/README.md), dividir los
textos por temas no mejoró el pronóstico de votos futuros frente al eje
global en las configuraciones seleccionadas en validación.

## Qué sabemos y qué queda abierto

| Pregunta | Evidencia disponible | Límite |
|---|---|---|
| C1 · ¿Un mismo eje anticipa dos temas? | En [Chile v5](chile-v5.md) una partición por cuatrienio anticipa previsión y seguridad pública en tres bloques. | Los temas se definieron por titular. Falta auditar la extracción de actores y signos. El resultado todavía no se ha replicado con temas abiertos. |
| C2 · ¿Se mantienen los bandos? | En el [panel chileno](chile-v5.md#continuidad-temporal) el 83,49 % y el 82,97 % de los actores comunes conserva su bando tras orientar las etiquetas. | Son dos comparaciones descriptivas. Las parejas repetidas podrían explicar parte de la continuidad predictiva. |
| C1 · DerStandard | En [dos trimestres de 2019](derstandard-pilot.md), una partición estimada en cada uno anticipa dos temas reservados. Mejora la predicción de votos individuales basada en frecuencias, salvo en deportes. | Paneles de unas 2.000 personas muy activas, con 1.277 en común. |
| C2 · DerStandard | Los [bandos de enero–marzo de 2019](derstandard-persistence.md) predicen temas políticos reservados hasta 2022, también en parejas nuevas. En la [PR 52](https://github.com/bpalas/signed-networks-cleavages/pull/52) el quiebre de octubre de 2021 baja a 1,5 puntos con 16 trimestres, por debajo de los 2 exigidos. | Solo personas que siguen activas. [Una aceleración también activa el detector](derstandard-memory.md). La reserva de 2022 ya se examinó según el informe paralelo. |
| Alcance fuera de Chile | En [Birdwatch](joint.md) ninguno de los diez pares supera Holm en el análisis principal. La conclusión es sensible al muestreo de notas. | La [comparación con cine y votaciones](cross-domain.md) deja abierta la generalidad del fenómeno. |

## Trabajo que puede avanzar en paralelo

1. **Lectura independiente.** Dos lectores clasifican los mismos 100 extractos
   del [piloto abierto](topic-pilot.md) sin ver los grupos. Conservar sus
   respuestas originales y conciliar después. Los 300 casos del
   [diccionario](chile-topics.md) corresponden a otra evaluación.
2. **Control temporal con los datos existentes.** Usar el [piloto por
   titulares](chile-v5.md) para ensayar el contraste de C2 descrito abajo.
   Se puede ejecutar aunque el descubrimiento de temas siga pendiente.
3. **Descubrimiento.** Las [dos auditorías del corpus](corpus-audit.md) están
   completas. Dejan sin tema entre el 66 % y el 78 % de los documentos.
   La fuente principal de capas es ahora la [taxonomía versión 1](policy-layers.md),
   pendiente de validar con dos lectores en 220 casos nuevos. EOM con mínimo
   100 queda como control de robustez.
   Registrar por grupo el asunto dominante, ambigüedad, concentración por
   actor y cobertura semestral. Revisar ejemplos de los grupos completos
   antes de darles nombre. Los identificadores del piloto pueden cambiar.

## C2 · Pruebas de alcance

La [auditoría de la red pública](memory-audit/README.md) encuentra que 1.900
de 2.018 observaciones nuevas ya comparten algún vecino de entrenamiento.
Con todo el historial, el [análisis estricto](predictive-memory.md) retiene
67 observaciones en el núcleo y 699 con asignación extendida. Ninguna tiene
además dos afiliaciones fechadas en el control de la Cámara. La prueba completa
es indeterminada. En v5 hay un [piloto previo en otra rama](https://github.com/bpalas/signed-networks-cleavages/pull/12)
con parejas ausentes solo del entrenamiento anterior.

### Propuesta original para v5

¿El eje anterior anticipa el signo de una relación entre actores conocidos
que nunca aparecieron juntos en el entrenamiento anterior?

- Usar las transiciones 2014–2017 → 2018–2021 y 2018–2021 → 2022–2025.
  Congelar el eje anterior. Evaluar previsión y seguridad por separado.
- Entre actores con pronóstico, separar parejas observadas en el entrenamiento
  anterior de parejas ausentes, sin distinguir el orden de los dos actores.
  Mantener los artículos completos en un solo bloque.
- En las mismas parejas comparar el acierto balanceado del eje con una
  predicción basada en la frecuencia de signos por actor del bloque anterior.
  Informar cobertura, número de parejas y recuentos por signo. Si falta un
  signo, marcar el contraste como no evaluable.
- Una ventaja limitada a parejas repetidas debilitaría la interpretación de
  persistencia más allá de esas relaciones. Una ventaja en parejas ausentes
  justificaría replicar el contraste con temas revisados. Las ventanas ya
  exploradas sirven para desarrollar el método.

## Cómo retomar el proyecto

Leer esta página, luego las [preguntas y criterios](questions.md) y la nota
del experimento elegido. El [roadmap](../roadmap.md) conserva las líneas
abiertas y el [README](../../README.md#layout) ubica código, pruebas y datos.
La [especificación](../spec.md) registra el destino editorial y la fecha interna.

Al cerrar un experimento, guardar en su nota la muestra, el comando, el
control, el resultado agregado y su principal limitación. Actualizar aquí la
decisión y el siguiente contraste, y marcar el hito en el roadmap. Mantener
textos, formularios, claves y asignaciones individuales fuera de Git en
`data/` o `results/`. Consultar los registros locales para conocer el progreso
de una ejecución en curso.

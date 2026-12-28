# Piloto 12 · ¿Se anticipan dos áreas futuras de la ONU?

**Exploratorio.** Extensión del [piloto 11](pilot.md) a datos ya analizados en [transferencia](../research/un-transfer.md) y [márgenes](../research/margins.md). Al escribir este protocolo conocemos los conteos de resoluciones divididas y los metadatos de repetición. Todavía no calculamos los aciertos de esta combinación. Se preservan las reservas del [plan](claims.md).

## Unidad y barrera temporal

Usar el [adaptador de Voeten vía TidyTuesday](../../scripts/vote_replication.py), 1990–2019, una resolución identificable por votación, una sola etiqueta y sin indicador positivo de enmienda o párrafo. Los indicadores ausentes quedan como desconocidos. Ausencia y abstención carecen de signo. Las seis etiquetas son colonialismo, desarme, desarrollo económico, derechos humanos, conflicto palestino y armas nucleares.

| Historia previa | Origen | Prueba |
|---|---|---|
| 1990–1994 | 1995–1999 | 2000–2004 |
| 1995–1999 | 2000–2004 | 2005–2009 |
| 2000–2004 | 2005–2009 | 2010–2014 |
| 2005–2009 | 2010–2014 | 2015–2019 |

Cada origen aporta 15 pares de exclusiones. Ajustar el panel y el eje exactamente como en el piloto 11, con las cuatro áreas permitidas y únicamente los dos quinquenios históricos. Exigir un voto explícito en cada área de cada quinquenio. Los dos destinos comparten predicción. No usar un panel común seleccionado a posteriori.

**Destinos principales.** Conservar solo la primera aparición entre 1990 y la fecha de la decisión en el universo elegible, ordenando por fecha e identificador antes de observar los signos. Usar la [normalización existente](../../scripts/continuity_audit.py) sobre la descripción completa, disponible en las 1.115 resoluciones. Hay 432 claves. El título corto falta en 82 casos. Una familia puede intervenir una sola vez como destino en la serie, aunque se repita en distintas exclusiones del mismo corte. Las descripciones previas de las áreas excluidas únicamente delimitan la población evaluada. Ningún voto de ellas afecta el ajuste. Se conserva la frecuencia histórica observada de las cuatro capas de entrenamiento. La novedad es relativa a esta fuente y a la coincidencia de descripciones normalizadas. No implica novedad semántica.

## G3 · Transferencia

- Puntuar solo decisiones con al menos tres votos válidos y ambos signos. Medir BA por decisión, media por área y menor ganancia de las dos áreas frente a tasas históricas con tamaños igualados y 100 desempates. Informar el eje anterior y el número de decisiones con al menos cinco votos de cada signo.
- Por destino usar la trayectoria reversible del [piloto judicial](../../scripts/margin_transfer.py) con 4.000 posiciones, semilla base 161803, avance de tres por exclusión en orden de origen y par lexicográfico. Mantener máscara y márgenes. Registrar desviación del estadístico y falta de variación. El mayor p de los dos destinos se ajusta por Holm en los **60** pares. Exigir ambos excesos positivos y p ajustado ≤ 0,05. Ausencia de eje, falta de decisiones y trayectoria constante reciben p = 1. Informar las tres causas por separado.
- Una diferencia de BA puede observarse incluso si la trayectoria es inmóvil. Informar por separado soporte predictivo, soporte para inferencia y conteos con ventaja en ambos asuntos. Mantener las filas sin soporte. Compartir países, años o resoluciones impide interpretar los 60 pares como réplicas independientes.

**Sensibilidades descriptivas.** Cambiar una condición a la vez. Admitir todas las decisiones futuras, limitar a las que además tienen título corto conocido y nunca repetido hasta entonces, dividir las tasas por la mediana, eliminar una de las cuatro capas de ajuste por turno e igualar el número de decisiones de las capas dentro de cada quinquenio histórico. Para esto último tomar sin reemplazo el mínimo disponible de cada quinquenio con diez sorteos fijos por par. Reajustar panel y eje al modificar las entradas. Informar cobertura y comparar sobre pares evaluables en ambos diseños. No seleccionar variantes por acierto ni aplicarles la decisión inferencial principal.

## G4 · ¿Se puede anticipar la ventaja?

Predecir la menor ganancia de BA sobre tasas usando solo los orígenes cuyo período de prueba ya terminó. Cada origen pesa igual y los pares se ponderan por igual dentro de él. Usar todos los pares con ganancia y covariables finitas, aunque el nulo sea inmóvil. La unidad de prueba es un quinquenio completo. Publicar el error cuadrático medio de los tres pronósticos temporales por separado.

1. Media histórica.
2. Intensidad (desacuerdo medio), actividad (votos válidos por país del panel), cobertura (panel sobre países con voto válido en las cuatro capas en conjunto) y tamaño relativo del bando menor entre clasificados. Variables calculadas en el origen.
3. Base ampliada con concentración, con memoria o con ambas.

Usar regresión lineal con penalización cuadrática fija de 0,1 sobre la suma de cuadrados de pendientes, error medio ponderado e intercepto libre. Estandarizar solo con los orígenes previos y descartar allí las variables constantes. Una reducción del error al incluir memoria debe compararse tanto con la base como con la base más concentración. Con tres bloques de evaluación y ventanas de entrenamiento solapadas, el contraste incremental general sigue indeterminado. Se trata de medir dirección, estabilidad y viabilidad. No elegir hiperparámetros, reservar una muestra nueva ni calcular intervalos suponiendo independencia entre exclusiones.

## Corrección de metadatos previa al cálculo de aciertos

Antes de ejecutar los pronósticos se detectó un cambio de formato. En 150 registros `descr` empieza por `A/` y contiene el código anual del orden del día. Para estos registros la **clave principal** usa `short`, donde aparece el título. En el resto se mantiene `descr`. Se excluye de los destinos por familia el acta 6006, sin título identificable. Resultan 335 familias en 1.114 decisiones. Ninguna cruza etiquetas. Se conserva la regla inicial de 432 claves como sensibilidad, junto a una decisión por familia dentro de cada quinquenio de destino para separar repetición entre años de repetición histórica. En el control estricto se exige además que el título corto exista y no se haya visto antes. La historia de ajuste sigue completa. Los 1.115 registros carecen de indicadores de enmienda y párrafo, por lo que el filtro no certifica que se votara la resolución completa.

# E5 · ¿Hay coaliciones que las propensiones individuales no explican?

## Protocolo previo a la comparación

Partimos del [contraste de transferencia](un-transfer.md). La unidad es un
tema en un quinquenio. Fijamos el estimador de proyectores con igual peso
desde los otros cinco temas y el acierto balanceado por votación dividida.
Comparamos dos predicciones sobre los mismos pares. La contemporánea usa
los cinco temas del período evaluado. La rezagada usa únicamente sus votos
del quinquenio anterior, con el mismo panel de actores evaluables.

- ONU, quinquenios de 1995 a 2019 con las reglas de elegibilidad del piloto.
  Si faltan decisiones divididas, informar el caso sin puntuar.
- Corte Suprema de EE. UU., los seis temas y nueve jueces del piloto.
  Usar 1995–1999 y 2000–2004 para la transferencia contemporánea.
  Evaluar transferencia desde el pasado en la segunda ventana.
- Nulo condicional uniforme en matrices de votos con los mismos totales por
  actor y decisión dentro del tema, manteniendo fija la máscara de ausencia.
  Usar una trayectoria reversible de 4.000 posiciones con el dato en un índice
  uniforme. Contraste superior con empates incluidos. Aplicar Holm al 5 %
  sobre todos los temas y ventanas de cada fuente y tipo de predicción.
  Registrar si el estadístico no varía. Evitar interpretar falta de variación
  como evidencia de ausencia de estructura.
- Describir por separado las votaciones con al menos un tercio de votantes
  válidos en cada lado, y las que tienen menos. Registrar también el tamaño
  del grupo estimado. Este corte facilita comparar fuentes de distinto tamaño.
- Simular bandos de 1, 5, 10, 20, 33 y 50 actores entre 100, con la misma
  probabilidad de error en cada voto. Separar orientación constante de la
  propuesta y orientación variable. Contrastar la predicción desde otros temas
  y la frecuencia individual de sí. La orientación se refiere al bando que
  vota sí en una resolución, sin cambiar la identidad de los grupos.

El análisis es exploratorio. Los períodos de ambas fuentes ya se han usado
en otros pilotos. No se seleccionarán ventanas ni pesos por significancia.

### Réplica adicional definida tras el primer análisis

El primer contraste mostró transferencia condicional en los seis temas
judiciales. Para comprobar su alcance con una composición distinta reservamos
los términos 2012–2014, tras verificar que los nueve identificadores de jueces
se mantienen desde 2010. Usaremos 2010–2011 para estimar los mismos cinco
temas de entrada por ronda. Evaluaremos el sexto solo en 2012–2014, con el
mismo nulo, corrección de Holm sobre seis y sin seleccionar por rendimiento.
Si una capa de entrenamiento carece de eje, se informará la limitación.
Además mediremos la concordancia de bandos entre ventanas consecutivas
del análisis inicial, sobre los mismos actores y permitiendo invertir etiquetas.

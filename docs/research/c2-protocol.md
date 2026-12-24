# Experimento 01 · protocolo exploratorio previo al cálculo

Entrenar en 2014–17 y evaluar en 2018–21 y 2022–25. Repetir de 2018–21
a 2022–25. Congelar el eje regularizado de chile_v5.fit (grado ≥5)
excluyendo previsión y seguridad. Predecir positivo dentro de cada bando.
Comparar en idénticas parejas con la media de las dos proporciones positivas
individuales de entrenamiento, pronosticando positivo si alcanza la proporción
global de entrenamiento. Medir la media de sensibilidad y especificidad.

Separar parejas sin dirección vistas y ausentes en entrenamiento, incluso
si empataron. Distinguir además las ausentes de entrenamiento que sí aparecen
en otros registros previos a la prueba (incluido el periodo intermedio).
Objetivo principal en cada tema y transición: parejas sin antecedentes
observables hasta el inicio de la prueba, con ambos actores clasificables.
Informar cobertura sobre las parejas de cada grupo. Sin ambos signos no se evalúa.

Piloto público de tesis: sumar positivos menos negativos por pareja y bloque,
agrupando los temas de entrenamiento, excluir empates y autocontactos.
Reservar pension_afp y seguridad. La agregación impide controlar por artículo.
Réplica privada v5: usar selección de titulares y doble mayoría del piloto v5.
Historia limitada al corpus filtrado disponible en cada versión.

Contraste unilateral con 1999 permutaciones del eje dentro de estratos de
grado y positividad de entrenamiento, semilla 428, Holm sobre seis pruebas
principales (faltantes cuentan como p=1). Referencia fija. Exigir ventaja
positiva y p ajustada <0,05. Para hablar de replicación entre temas exigir
ambos en la misma transición. Intervalo descriptivo del 95 % de la ventaja
por bootstrap pareado de parejas dentro de cada signo (1999 réplicas).
Ese intervalo ignora dependencia por actor. Las ventanas se solapan y ya
fueron exploradas. No interpretar como validación independiente.

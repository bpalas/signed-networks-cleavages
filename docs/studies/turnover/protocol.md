# Estudios 15B, 15C y 16 · Identidad y continuidad

**Diseño de desarrollo anterior a los nuevos cálculos.** G2 y G6. Conocemos la cobertura y los resultados de los pilotos judiciales. Usamos exclusivamente períodos explorados. No hay prueba confirmatoria.

## Dos preguntas y una referencia común

- **Identidad estricta.** Estimar un único candidato $z$ fuera de las cuatro capas de evaluación. Usar [15A](../../paper/mathematical-properties.md) con tolerancia cero, incluidos empates y falta de soporte. El óptimo exacto admite cero cambios por definición.
- **Continuidad descriptiva.** Estimar por separado el óptimo $w_a$ en cada capa. Exigir unicidad, dos integrantes o más por bando y margen positivo de ese óptimo en su capa. Para cada capa contar los cambios $k_a=\min(d_H(z,w_a),d_H(z,-w_a))$. Calcular $R=\max_a k_a$. Informar la curva completa $\Pr(R\le r)$ para $r=0,\ldots,4$, sin elegir el corte que favorezca la muestra. Si una capa no es evaluable, no contarla como éxito ni sacarla del denominador de réplicas. Reportar cobertura de esta curva separada del veredicto de 15A.
- **Dos medidas distintas.** Si cambian $k$ de $n$ integrantes sobre un panel fijo, exactamente $k(n-k)$ parejas cambian de relación. El recambio de personas que entran y salen del panel es otro fenómeno. Informar la cobertura del panel común. Para nueve personas hay una orientación más próxima única. Informar también la unión de quienes se apartan del ajuste en alguna capa. La intersección de personas estables es descriptiva, no un grupo seleccionado para repetir la prueba.
- **Comparación.** Coseno sin diagonal entre las matrices de exceso con pesos uniformes. Informar si las dos comparaciones entre temas y las dos entre períodos superan o igualan 0,5. Esta referencia geométrica simplificada no incluye la corrección de ruido del estudio 14. Ejecutar además el método original revisado del 14 sobre las cuatro capas reales en 15C.

## Panel común de desarrollo

SCDB 2015, misma huella y decisiones consolidadas del piloto 11. Solo decisiones divididas, al menos tres votantes. Panel fijado por participación en las cuatro áreas de ajuste de 1995–1999 (economía, federalismo, primera enmienda y área judicial). Ajustar sobre la media de las cuatro matrices, igual peso por área. No usar las áreas de prueba para elegir integrantes. Evaluación en derechos civiles y penal, períodos judiciales 1995–1999 y 2000–2004. Solo el segundo bloque es futuro. La elección de áreas y fechas se hizo por cobertura ya conocida.

El signo de mayoría o disidencia es un rol judicial. Para cada pareja usar la fracción de coincidencias en sus decisiones comunes menos el acuerdo esperado al sortear votos dentro de cada decisión con el mismo número de votos por lado y máscara de participación. Con $m$ votantes y $b$ disidentes, esa referencia vale $1-2b(m-b)/(m(m-1))$. Dar el mismo peso a cada caso dentro de cada pareja. Esta referencia permite variar las tasas individuales, una limitación a evaluar.

## 15B · Calibración bajo mecanismos conocidos

Semilla 15021, 400 réplicas por condición, una cuadrícula por réplica. Conservar de la Corte solo participación y número de disidentes en cada caso. Plantar dos bandos de 5 y 4 personas al azar. En cada caso, con probabilidad $s$, escoger equiprobablemente uno de los bandos para el disenso, sortear disidentes dentro de él hasta completar la cuota y, si es necesario, completarla en el otro. En el resto sortearlos entre todos. Ajustar de nuevo en cada réplica. El tamaño de efecto $s$ pertenece a este generador y no equivale al parámetro del estudio 13.

- Ensayar $s=0{,}35;\ 0{,}65;\ 0{,}90$ y de 0 a 4 cambios de posición comunes a ambos temas en el segundo período. Alternar el bando de origen de quienes se mueven, comenzando por el mayor.
- Controles sin señal, propensiones fijas sin eje de asunto (orden individual fijo más ruido), intensidad que cae de 0,90 a 0,35, bloque de tres decisiones que comparte sorteos a 0,65, temas cruzados y mezcla de dos ejes persistentes a 0,90 con pesos 80/20 que se invierten entre períodos. El eje auxiliar dista cuatro movimientos del primero.
- Medir la frecuencia de éxito estricto en toda la familia de cuatro celdas, contradicciones, abstención, recuperación del ajuste, cobertura de los óptimos y curva por radio. Informar intervalos de Wilson del 95 % para proporciones de Monte Carlo. En escenarios con eje conocido, el éxito estricto es un error si $k>0$. Para cada $r$, el error por aceptar un recambio mayor del admitido se estudia con $k>r$. La mezcla carece de una etiqueta única de verdad.
- Como orientación de desarrollo heredada del 13, mirar si se alcanza 80 % de detección con 10 % de aceptaciones incorrectas como máximo. Informar por fuerza y mecanismo. No elegir un radio universal ni interpretar esto como validación externa.

## 15C · Comprobación empírica

Ejecutar después de 15B aun si el método falla, como diagnóstico. Guardar solo agregados por capa. Repetir 1.000 veces (semilla 15022) remuestreando los casos completos dentro de cada una de las ocho tablas, volviendo a ajustar y evaluar. Informar estabilidad de la conclusión y de la partición de ajuste, sin interpretarlas como probabilidades poblacionales.

Como sensibilidad a tasas individuales, repetir el cálculo sobre el exceso de acuerdo respecto de trayectorias reversibles con márgenes de juez y caso fijos. Usar tres trayectorias de 1.000 posiciones por tabla con semillas independientes, misma máscara y proyección, declarando sin soporte una pareja inmóvil. Esta es una aproximación al centrado, sin garantía de mezcla. Para el 14 usar tres ejecuciones con el muestreo revisado de 39 comparaciones y reportar los cuatro veredictos en cada una. Las repeticiones miden sensibilidad numérica.

## 16 · Alcance fuera de la Corte

Ejecutar tras 15C. Contrastar el Senado de EE. UU. en períodos de desarrollo y DerStandard sobre datos disponibles. Los protocolos por fuente se fijan antes del cálculo. Distinguir aplicaciones de la regla exacta de mediciones parciales de continuidad, tasas y estructura. No equiparar una proyección de votos a un vínculo directo, estimar el clivaje completo con tablas agregadas ni combinar las fuentes como réplicas intercambiables.

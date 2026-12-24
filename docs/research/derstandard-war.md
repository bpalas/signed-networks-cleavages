# DerStandard · ¿Tiene la guerra en Ucrania una división propia?

## Plan fijado antes de calcular aciertos

Escrito el 24 de diciembre de 2026. **Exploratorio.** La pregunta surge de un
[resultado anterior](derstandard-2022.md) sobre los mismos votos: los bandos aprendidos en
artículos de guerra de enero–marzo de 2022 acertaban el 71,6 % en abril–diciembre. Aquí
se comprueba si eso va más allá de la ventaja de aprender en el propio asunto. De este
diseño solo se había mirado la cobertura.

**Asuntos.** Guerra (`international` con etiqueta Ucrania o Rusia) y cuatro de control:
`usa`, `deutschland`, `korruptionsvorwuerfe` y `bildung`. **Política general** es el resto
de `international` e `inland`, sin guerra, coronavirus ni esos cuatro asuntos.

**Tiempo.** Aprender en artículos de marzo–junio de 2022, todos posteriores a la invasión.
Probar en artículos de julio–diciembre.

**Panel.** Personas con al menos 50 votos en marzo–junio en guerra, en `inland` y en el
resto de `international`.

**Ventaja propia** de un asunto: acierto en ese asunto de los bandos aprendidos en él, menos
el de los aprendidos en política general. Todos aprenden con 50.000 votos, sorteando
artículos completos, con la media de 20 sorteos. Acierto balanceado por comentario,
igual peso por hilo, sobre los mismos comentarios. Intervalos del 95 % con 1.000
remuestreos de artículos.

**Regla.** La guerra tiene una *división propia* si se cumplen las dos condiciones:

1. ventaja propia ≥ 5 puntos, con intervalo mayor que cero;
2. supera la de **cada** control en ≥ 2 puntos, con intervalo de la diferencia mayor que cero.

Si solo cumple la primera, es la especialización normal de cualquier asunto.

**Descriptivo.**

- Correlación entre el eje del asunto y el general, corregida por la fiabilidad de cada uno
  (mitades de artículos). Cerca de 1 es el mismo eje y cerca de 0 ejes independientes.
- Precisión de acuerdos y conflictos frente al azar, con todos los votos disponibles, también
  en parejas sin comentario común en los datos de enero–junio de 2022.
- Ventaja propia solo con comentarios de autores no votados por el panel en marzo–junio.

**Límites.** El panel es pequeño y muy activo. Los intervalos no recogen la incertidumbre
de elegir a las personas. Una división propia no identifica posiciones ni causas.

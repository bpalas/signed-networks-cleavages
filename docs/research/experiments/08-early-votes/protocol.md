# 08 · Protocolo de confirmación

Escrito el 25 de diciembre de 2026, antes de leer ningún voto del Parlamento Europeo posterior a julio
de 2024. De esa legislatura solo se contaron las votaciones por semestre y tema: 471 utilizables, sin
aplicar todavía el filtro de votaciones disputadas. El [sello](protocol-seal.json) guarda la huella de
este texto y del código. El programa no abre los datos si algo cambia y solo se ejecuta una vez.

**Pregunta.** ¿Bastan 10 votos para saber si un asunto nuevo corta el eje principal?

**Datos.** Votaciones principales con un solo tema, una por procedimiento, con al menos 5 % de minoría.
Solo asuntos sin un texto parecido entre los votados antes en la legislatura.

**Procedimiento.** Es el de la exploración con un cambio: los ejes se reajustan cada mes con lo votado
antes en la misma legislatura (hasta 24 meses), desde que hay 60 votaciones. Se revelan 10 votos al
azar y se evalúa con otras personas. Un asunto corta el eje si este explica menos de una cuarta parte
de su votación. Cinco sorteos por votación. Intervalos del 95 % remuestreando bloques de semestre y tema.

**Ensayo previo.** Con la legislatura 2019–2024, ya explorada, el mismo programa da un AUC de 0,84 (0,82
a 0,87), y 0,87 (0,84 a 0,91) en votaciones divididas ([tabla](rehearse-tests.csv)).

## Criterio principal

**Se confirma** si se cumplen las tres condiciones con 10 votos al azar:

1. El AUC para detectar los asuntos que cortan el eje tiene su límite inferior por encima de 0,75.
2. Lo mismo en votaciones divididas, con al menos 20 % de minoría.
3. Supera a un rival que solo mira qué tan unánimes son los 10 votos, con intervalo mayor que cero.

Si falla alguna, el resultado es «no confirmado». Si en una condición hay menos de 15 votaciones que
corten el eje o menos de 15 que no, es «indeterminado».

## Secundarios, cada uno con su intervalo y sin corrección

- Elegir a quién mirar detecta mejor que el azar: diferencia mayor que cero.
- Los ejes predicen los acuerdos entre parejas mejor que el grupo político: diferencia mayor que cero.

**No se espera** que los ejes detecten el corte mejor que el grupo político. En el ensayo previo empatan
(0,84 y 0,85), y en votaciones divididas el grupo gana por 3,4 puntos. Se informa en todo caso.

## Límites conocidos

- La reserva es de la misma institución. Confirma en el tiempo, no en otro contexto.
- Los partidos cambian de peso entre legislaturas, y al inicio hay pocos votos para estimar los ejes.
- Los votos se revelan a la vez. No mide cuánto tarda en saberse en la práctica.

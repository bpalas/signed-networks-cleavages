# 10 · Protocolo de confirmación

Escrito el 26 de diciembre de 2026, **antes de descargar ningún voto de la Cámara de Representantes**. Todavía
no está sellado: se puede discutir y cambiar. Al sellarlo queda guardada la huella de este texto y del código, y
el programa no abre los datos si algo cambia después.

**Pregunta.** Cuando cambia la polarización, ¿cambian también los bandos?

**Reserva.** Los votos nominales de la Cámara de Representantes de EE. UU., congresos 1 a 118 (1789–2024), en
[Voteview](https://voteview.com). El proyecto nunca los ha usado ni descargado. De la Cámara solo usó una red de
menciones en debates de 2005 (ConVote).

**Por qué no la ONU de 1946 a 1979.** Era la primera idea. La ONU de 1980 a 2019 vota en 26 a 43 días cada cinco
años, y con las votaciones de un día juntas solo se pueden medir 5 cambios, ninguno seguro. Esa reserva no podría
dar una respuesta. Sigue cerrada, igual que el Senado 101–114.

**Procedimiento.** El del [ensayo con el Senado](README.md), sin cambiar ningún número:

- Votaciones con al menos 2,5 % en el lado perdedor. Las de un mismo día van juntas.
- Personas con 20 votos o más en todas las fechas que se comparan. Al menos 15 personas y 30 días por congreso.
- **Cambio seguro de intensidad:** su intervalo del 90 % no incluye «igual». El intervalo suma el error y el
  vaivén de los asuntos, medido en la propia Cámara entre la primera y la segunda mitad de cada congreso.
- Los promedios llevan intervalos del 95 % que remuestrean décadas enteras.

## Primero, el medidor

Cada congreso se parte en dos mitades de tramos alternados, entre las que nada cambia. **Si algo de esto no se
cumple, el resultado no se interpreta.**

| Tiene que cumplirse | Senado, ya visto |
|---|---:|
| Como mucho un 10 % de falsos cambios de intensidad | 2 % |
| Queda en promedio al menos el 95 % de la división | 101 % |
| Las divisiones débiles no parecen perder más bandos: la correlación de la predicción 2 no es positiva con seguridad | −0,25 (−0,41 a −0,06) |

## La respuesta

| | Predicción | Se cumple si | Senado, ya visto |
|---|---|---|---:|
| **1a** | La intensidad cambia de verdad entre congresos seguidos | Los pasos con cambio seguro superan el 10 % que daría el azar | 25 % (14 a 36) |
| **1b** | En esos pasos los bandos siguen | Queda en promedio más del 80 % de la división | 90 % (87 a 93) |

Cada una **se cumple** si todo el intervalo está del lado previsto, **falla** si está todo del otro lado y
queda **indeterminada** si lo cruza, o si hay menos de 10 casos.

- **Confirmado: los bandos siguen.** Se cumplen 1a y 1b.
- **Refutado: los bandos cambian también.** Se cumple 1a y falla 1b.
- **Sin respuesta.** Todo lo demás. Si 1a no se cumple, la polarización no cambió lo suficiente para preguntar.

La respuesta vale para los pasos con cambio seguro. De los demás se informa cuánto queda, sin regla.

## Dos predicciones más

Se juzgan con la misma regla, cada una por separado. No cambian la respuesta anterior.

| | Predicción | Se cumple si | Senado, ya visto |
|---|---|---|---:|
| **2** | Donde la división es débil se pierden más los bandos | La correlación de rangos entre la intensidad al empezar y lo que queda es mayor que 0 | 0,53 (0,29 a 0,69) |
| **3** | Los bandos se pierden con los años, aunque la intensidad sea parecida | A 8 años queda menos división que a 2, entre pares de fechas con una intensidad de 0,80 a 1,25 veces la anterior | 8 puntos menos (4 a 13) |

La 3 usa a las mismas personas a 2, 4 y 8 años.

## También se informa, sin regla

- La matriz completa y los casos seguros de cada casilla.
- Lo que queda por tercios, según la intensidad al empezar y según el tamaño del salto. En el Senado los saltos
  más grandes conservan el 81 % y los más pequeños el 93 %.
- Los resultados por época: desde 1789, 1867, 1933 y 1989. En el Senado, 17 de los 25 cambios seguros empiezan entre
  1867 y 1931. Desde 1989 es la única época que el ensayo no vio.
- Los pasos que empiezan en 1791, 1821, 1823 y 1849, en que el Senado pierde con seguridad más de un quinto de
  la división. En la Cámara deberían conservar menos que el resto (permutación, p < 0,05). La historia de esos
  partidos es conocida, así que esto prueba el medidor y no descubre nada. En el Senado es circular.

## Límites conocidos

- **Es el mismo país, con los mismos partidos.** Confirma con otras personas y otras votaciones, no en otro
  contexto.
- **La historia del Congreso está muy estudiada.** Las cifras de la Cámara no se han visto con este medidor,
  pero su trayectoria general se conoce.
- **La agenda no está del todo descontada.** Si un congreso entero se dedica a otro asunto, eso cuenta como cambio
  de intensidad. La pérdida de bandos con los años también puede venir de que cambian los asuntos.
- **Si el programa se rompe** después de abrir los datos y antes del veredicto, solo se arregla la rotura. Se anota
  aquí y se vuelve a sellar. Cada sello y cada apertura quedan escritos en `protocol-seal.json`. Con un veredicto
  ya no se puede repetir.

## Cómo se ejecuta

```bash
.venv/bin/python -m scripts.divides_confirm rehearse   # el Senado, ya abierto
.venv/bin/python -m scripts.divides_confirm seal
.venv/bin/python -m scripts.divides_confirm confirm    # descarga unos 600 MB y abre la Cámara
```

Ensayo: [veredicto](rehearse-tests.csv), con los [cambios](map-senate.csv) y las
[distancias](distances-senate.csv) del Senado.

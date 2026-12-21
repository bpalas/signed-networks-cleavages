# Cl2 · ¿Qué predice un eje común una vez fijadas las frecuencias individuales?

[Seguimiento temporal con ambas direcciones y el historial de cada capa](directional-transfer.md).

**Piloto exploratorio.** El [perfil DF4](df4-profile.md) compara la alineación
con signos permutados entre parejas. Ahora preguntamos cuánto del acierto queda
cuando la referencia conserva además información de cada actor. Se mantienen
la capa reservada, los bandos estimados por PCD en Rust sin ella y el acierto
ordinario Align de la tesis. Las 34 mediciones observadas coinciden con las
anteriores a cinco decimales. El cambio está en la distribución de referencia.

## Resultado

Excesos en puntos porcentuales de acierto. En cada capa usamos el menor exceso
entre variantes y corridas, luego la mediana entre capas. No interpretamos el
mínimo como un límite de confianza.

| Red | Signos permutados | Referencia condicional | p de mayoría | Holm entre proyecciones |
|---|---:|---:|---:|---:|
| Senado de EE. UU. | +42,20 | +13,51 | 0,0025 | 0,0075 |
| ONU | +2,61 | −0,01 | 1 | 1 |
| MovieLens 1M | +0,79 | −0,84 | 1 | 1 |
| Chile RED-V5, grados con signo fijos | +22,17 | +10,44 | 0,005 | — |

Las tres primeras redes se proyectan desde matrices de respuestas. Chile usa
relaciones directas y un contraste separado añadido después de examinar el
Senado. Los excesos miden distancias a referencias distintas. Ver [resumen de
proyecciones](cl2-summary.csv), [detalle por capa](cl2-margins.csv) y
[control chileno](cl2-degrees.csv). No se modifican los veredictos históricos.

- **Senado, congresos 115–117.** Los bandos estimados con nominaciones
  anticipan el resto de las votaciones con al menos +26,63 puntos de exceso.
  Al reservar nominaciones, el mínimo es +0,39. En esa variante se acierta
  el 99,20 % y la referencia ya alcanza el 98,81 %. Un techo alto reduce
  la mejora posible. Dos tipos de trámite dan una mediana poco representativa.
- **ONU, 1995–2019.** En derechos humanos el exceso pasa de −27,33 puntos
  sin centrar a +10,26 centrando por resolución. El resultado global no
  supera el requisito de robustez entre proyecciones. Esto es compatible con
  la [prueba por votación](margins.md), que usa otro estimador, ponderación
  y período. La cola superior no prueba una asociación negativa.
- **MovieLens.** En los seis géneros sin centrar, el acierto observado es
  inferior al promedio condicional. Algunas capas centradas dan exceso positivo.
  El resultado anterior frente a signos permutados depende del nulo.
- **Chile, 2014–2025.** En previsión queda al menos +10,44 y en seguridad
  +7,16. Ambas superan la referencia incluso limitando los datos a relaciones
  marcadas como citas textuales. El resto heterogéneo aporta +16,41. Entre
  las cuatro combinaciones por tema, el mayor p unilateral es 0,005 en
  seguridad y 0,0025 en las otras dos. El subconjunto de citas no valida
  automáticamente las etiquetas. Las ventanas están agrupadas.

## Qué se conserva

En las proyecciones, cada matriz actor × objeto de la capa retirada se
aleatoriza por separado en cada período. En cada barrido emparejamos actores
al azar y redistribuimos uniformemente los signos sobre objetos en los que
ambos respondieron con signos opuestos, conservando la oposición. Quedan
fijos los ausentes y el número de respuestas de cada signo por fila y columna.
Las calificaciones son binarias según el [protocolo previo](df4-profile.md).
En cada posición proyectamos otra vez, con y sin centrar, y agrupamos por
pareja. Los empates se descartan en cada posición, por lo que el número de
parejas evaluables puede cambiar. Se registran sus extremos.

Para Chile agrupamos por pareja dentro de la capa reservada y tomamos el signo
del saldo. En cada barrido dividimos aleatoriamente los actores en dos partes.
Emparejamos actores de la primera y redistribuimos los signos de sus vínculos
opuestos con vecinos comunes de la segunda. Cada vecino conserva un vínculo
de cada signo en el par. Se mantienen exactamente la simetría, la topología
y los grados positivos y negativos por actor de la capa agrupada. No se fijan
los pesos ni los grados de cada ventana. El promedio de la fracción de signos
evaluados que cambia frente al original va de 11,7 % a 42,9 % según la corrida.

## Inferencia y límites

La hipótesis condicional es uniformidad de las configuraciones compatibles
con las restricciones, dado el entrenamiento. El eje permanece fijo porque
solo se aleatoriza la capa retirada. Cada emparejamiento aplica intercambios
reversibles en conjuntos disjuntos. Su mezcla aleatoria y sus potencias
preservan reversibilidad. Como en el [control de márgenes](margins.md),
insertamos la observación en una posición uniforme de una trayectoria de
400 estados y simulamos desde ella en ambas direcciones. El p es la fracción
de posiciones que igualan o superan el acierto observado, incluida la propia
observación. Su resolución es 0,0025. Los estados están correlacionados.

Para cada capa usamos el mayor p entre las dos variantes y dos corridas con
semillas distintas y dos o cuatro barridos por transición. Aplicamos la
[conjunción parcial](df4-profile.md) de mayoría estricta y Holm entre las
tres redes proyectadas. Las corridas son controles de sensibilidad, no
réplicas empíricas. La prueba de posición aleatoria no requiere mezcla completa
bajo el nulo, pero una cadena con poca movilidad pierde potencia y su media
puede describir solo una parte del espacio. Por ejemplo, en la ONU sin
centrar hay apenas dos valores distintos de acierto en una trayectoria de
colonialismo. Conviene estudiar trayectorias más largas antes de interpretar
los excesos como estimaciones precisas.

**Siguiente prueba.** Repetir en períodos separados, sin seleccionar temas
por sus resultados, y comparar el exceso local con el rezagado en las mismas
parejas. Así se conecta Cl2 con Cl3. Este piloto no demuestra persistencia,
realineamiento ni universalidad.

## Reproducción

Desde la raíz, con Python instalado en modo editable y una carpeta nueva.

```bash
cargo build --release --locked --manifest-path rust/Cargo.toml
OPENBLAS_NUM_THREADS=1 python -m scripts.df4_margins results/cl2-run
# Solo con el corpus privado disponible
OPENBLAS_NUM_THREADS=1 python -m scripts.df4_degrees results/cl2-run/cl2-degrees.csv
python -m pytest tests/test_df4_margins.py
```

Los scripts verifican los aciertos contra [el perfil guardado](profile-units.csv)
y solo exportan agregados. Los ficheros de bandos quedan en directorios temporales.

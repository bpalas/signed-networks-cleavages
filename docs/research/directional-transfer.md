# ¿Una capa anticipa a otra mejor que su propio pasado?

La [alineación condicional](cl2-conditional.md) agrupó varios períodos.
Aquí separamos la capacidad de transferir una división hacia el futuro de
la ventaja de usarla en lugar del historial de la capa objetivo. El piloto
conecta Cl2 y Cl3 y mantiene intacto el [veredicto DF4](../df4.md).

## Diseño

Para pronosticar B en el período siguiente, estimamos por separado los bandos
de A y B en el período t con PCD de Rust. En cada pareja predecimos el producto
de los signos de pertenencia. Usamos exactamente las parejas observadas en B
con pronóstico no neutral de ambos modelos. Invertimos luego A y B.

$$L_{A\to B,t}=\operatorname{Align}(z_{A,t},G_{B,t+1}),\qquad
D_{A\to B,t}=L_{A\to B,t}-L_{B\to B,t}.$$

L es el acierto ordinario. D compara dos pronósticos alternativos. Para medir
cuánto añade A a un modelo conjunto habría que entrenar también con A y B.

**Límite de la comparación.** En las parejas donde los pronósticos coinciden,
la diferencia de aciertos es cero. En las demás vale +1 o −1. Así, si difieren
en d de m parejas, el valor absoluto de D no puede superar d/m. La columna
`disagreements` permite reconocer cuándo la comparación es imposible.

Las fuentes y las variantes son las del [perfil](df4-profile.md). El Senado
usa nominaciones y resto de votaciones, con proyección cruda y centrada.
Chile usa solo previsión y seguridad por titular, con el corpus completo
e interacciones marcadas como citas textuales. El año identifica el inicio
de un cuatrienio. En ambos casos se condiciona en la presencia de la pareja
futura para puntuar su signo. No se predice si la pareja aparecerá.

## Primera corrida

Exceso de L sobre el promedio de su trayectoria condicional en la variante
más conservadora y rango de D observado entre variantes, en puntos porcentuales.
Los p ajustados de la tabla corresponden a L.

| Red y transición | Origen → objetivo | Exceso mínimo | D observado | p Holm |
|---|---|---:|---:|---:|
| Senado 115 → 116 | Nominaciones → resto | +28,57 | −1,01 a 0 | 0,010 |
| Senado 116 → 117 | Nominaciones → resto | +10,08 | −3,91 a 0 | 0,010 |
| Senado 115 → 116 | Resto → nominaciones | +0,20 | 0 a +0,32 | 0,010 |
| Senado 116 → 117 | Resto → nominaciones | −0,06 | 0 a +3,96 | 0,990 |
| Chile 2014 → 2018 | Seguridad → previsión | +5,25 | −3,91 a −0,80 | 0,490 |
| Chile 2018 → 2022 | Seguridad → previsión | +7,96 | −2,33 a +2,69 | 0,031 |
| Chile 2014 → 2018 | Previsión → seguridad | +1,78 | −18,18 a +0,79 | 0,823 |
| Chile 2018 → 2022 | Previsión → seguridad | +2,36 | −11,06 a −10,05 | 0,638 |

**Ninguna de las ocho comparaciones mostró ventaja robusta de sustitución.**
Para D todos los p ajustados fueron 1. Con la proyección centrada del Senado
los bandos de las dos capas coinciden salvo orientación y d es cero en las
cuatro pruebas. En Chile, en la última transición, los bandos de seguridad
aciertan 67,47 % frente a 64,78 % del historial de previsión en 372 parejas.
Al limitarse a citas textuales, aciertan 63,57 % frente a 65,89 % en 258 parejas.
La selección de actores y parejas también cambia con el filtro.

## Inferencia

En cada objetivo se evalúan los dos predictores sobre una misma trayectoria
reversible de 800 posiciones con la observación en posición uniforme y cuatro
barridos entre posiciones. Usamos los [intercambios condicionados](cl2-conditional.md)
solo en la ventana futura. Conservamos participación y márgenes por votante y
votación en el Senado, y topología y grados de cada signo en Chile. Al volver
a proyectar el Senado pueden cambiar los empates y el denominador, que sigue
siendo idéntico para ambos predictores en cada posición.

Para L y D calculamos por separado la proporción de posiciones que igualan
o superan el valor observado. Tomamos el mayor p entre variantes y aplicamos
Holm a las ocho direcciones y transiciones de cada familia. El contraste de D
pregunta si la ventaja observada es excepcional bajo el nulo condicional del
objetivo. No es una prueba general de igualdad de precisión ni de causalidad.
Los intervalos de la tabla describen variantes, no incertidumbre muestral.

[Detalle inicial](directional-units.csv) · [Resumen inicial](directional-summary.csv).
`actors` cuenta actores con bando en ambas capas de entrenamiento y `pairs`
las parejas puntuadas de `available` posibles en el objetivo observado.
`gain_excess` descuenta de D su propia media nula.

## Sensibilidad y decisión

Con otra semilla y ocho barridos, las mismas cuatro transferencias superan
la referencia al 5 % y ninguna gana robustamente al historial propio.
Seguridad → previsión en la última transición chilena mantiene p ajustado
0,03125 y un exceso mínimo de 8,36 puntos. En la primera transición chilena
el exceso mínimo en sentido inverso cambia de signo, de +1,78 a −3,75 puntos.
El filtro más exigente deja solo 66 de 621 parejas y poca movilidad del
estadístico. La repetición computacional no constituye una réplica empírica.
[Detalle de sensibilidad](directional-units-sensitivity.csv) ·
[Resumen de sensibilidad](directional-summary-sensitivity.csv).

Interpretamos estos resultados como compatibles con un eje compartido.
Dos transiciones por red no permiten identificar una capa que lidere cambios.
La siguiente prueba es comparar la pérdida de acuerdo entre ventanas con la
que se obtiene al reestimar bandos en dos submuestras de la misma ventana,
igualando la cobertura. Conviene medir primero cuántas parejas permiten
distinguir los pronósticos, antes de buscar un efecto de anticipación.

## Reproducción

Con el entorno Python instalado y [las fuentes originales](df4-profile.md),
incluido el corpus privado de Chile, usar carpetas nuevas. Solo se publican
agregados.

```bash
cargo build --release --locked --manifest-path rust/Cargo.toml
OPENBLAS_NUM_THREADS=1 python -m scripts.directional_transfer results/direction1
OPENBLAS_NUM_THREADS=1 python -m scripts.directional_transfer results/direction2 --sensitivity
python -m pytest tests/test_directional_transfer.py
```

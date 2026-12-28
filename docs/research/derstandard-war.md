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

> **Aclaración del 28 de diciembre.** Los 50.000 votos son un mínimo. Se sortean artículos completos hasta
> alcanzarlos y el último entra entero, así que cada sorteo puede pasarse. El exceso no se midió.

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

## Resultado

**No se cumple la regla: la guerra no es un caso único.** Su ventaja propia es grande, 15,8
puntos, pero la de los casos de corrupción es igual. En Alemania y educación casi no hay
ventaja, así que tampoco es la especialización de cualquier asunto. Esa posibilidad, dos
asuntos fuertes y otros sin ella, no estaba prevista en la lectura fijada.

| Asunto | Bandos propios | Política general | Ventaja propia (IC 95 %) | Guerra menos control (IC 95 %) | Correlación de ejes |
|---|---:|---:|---:|---:|---:|
| Guerra | 78,1 % | 62,3 % | 15,8 (14,8 a 16,8) | | 0,70 |
| Corrupción | 76,9 % | 61,0 % | 15,9 (13,4 a 17,9) | −0,1 (−2,4 a 2,6) | 0,58 |
| EE. UU. | 69,2 % | 61,5 % | 7,6 (6,1 a 9,1) | 8,2 (6,5 a 10,1) | 0,83 |
| Educación | 57,3 % | 55,4 % | 1,9 (0,5 a 3,5) | 13,9 (12,0 a 15,7) | 0,88 |
| Alemania | 57,6 % | 58,4 % | −0,8 (−2,6 a 1,4) | 16,6 (14,2 a 18,6) | 0,84 |

- El panel tiene 1.871 personas. La guerra se prueba en 300 artículos de julio–diciembre.
- **No es una división transversal.** El eje de la guerra comparte bastante con el general
  (0,70, de 0,67 a 0,73). Corrige la lectura provisional del [análisis anterior](derstandard-2022.md).
- Con autores no votados en marzo–junio la ventaja de la guerra se mantiene (15,4 puntos).
- Entre sorteos de artículos la ventaja varía (desviación de 3,7 puntos en guerra y 5,7 en
  corrupción). Los intervalos no lo incluyen.
- Educación y Alemania tienen ejes propios poco fiables (0,19 y 0,35 entre mitades). Su falta
  de ventaja puede deberse a que dividen poco o a que 50.000 votos no bastan.

### Precisión frente al azar en artículos de guerra

Julio–diciembre de 2022, todos los votos disponibles de marzo–junio. «Azar» es la frecuencia
del signo en esas parejas. Las inéditas no compartieron ningún comentario en los datos usados
de enero–junio de 2022 (`inland`, `international` y pandemia). Antes o en otros temas sí pudieron.

| Parejas | Bandos | Acuerdos: precisión / azar | Conflictos: precisión / azar | Conflictos detectados |
|---|---|---:|---:|---:|
| Todas (552.651) | Guerra | 97,9 / 86,4 % | 40,5 / 13,6 % | 89 % |
| | Política general | 94,2 / 86,4 % | 25,0 / 13,6 % | 75 % |
| **Inéditas (18.797)** | **Guerra** | **95,6 / 73,3 %** | **56,2 / 26,7 %** | **91 %** |
| | Política general | 86,9 / 73,3 % | 38,6 / 26,7 % | 77 % |

En inéditas, el intervalo del 95 % por personas para los bandos de guerra es de 94,4 a 96,5 %
en acuerdos y de 51,3 a 60,8 % en conflictos. Fuera de la guerra no ayudan: en política general
aciertan 31,5 % de los conflictos en inéditas, frente a 32,3 % de los bandos generales y 23,5 %
del azar.

## Réplica

El patrón se repite en 2013–2021 y se puede anticipar: ver
[divisiones por asunto](derstandard-subjects.md).

Tablas: [ventaja propia](derstandard-war-axis.csv) y [precisión](derstandard-war-precision.csv).

```bash
.venv/bin/python -m scripts.derstandard_war        # crea los datos intermedios
.venv/bin/python -m scripts.derstandard_war_axis
```

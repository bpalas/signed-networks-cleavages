# 01b · ¿Podemos mejorar la precisión del signo más difícil?

Extensión exploratoria del [experimento 01](../c2-pilot.md). Los resultados
del eje original en Chile ya eran conocidos. Fijamos las reglas siguientes
antes de calcular los nuevos pronósticos.

## Decisión

Medimos por separado los aciertos entre todos los acuerdos pronosticados
y entre todos los conflictos pronosticados. La menor de ambas precisiones
es el objetivo. Igualarlas empeorando la más alta carece de utilidad.

- Comparar sobre **las mismas parejas**, sin abstenciones adicionales.
  Conservar como candidato el eje original. Exigir al menos 40 % de
  sensibilidad por signo y que ni el acierto balanceado ni la mayor
  precisión caigan más de 2 puntos porcentuales frente al eje.
- En validación, maximizar la menor precisión entre los candidatos admisibles.
  Desempatar por acierto balanceado, después por cercanía del umbral a cero
  y preferir el eje si persiste el empate. Si ninguno cumple, conservar el eje.
  En prueba exigir de nuevo los límites y una mejora de al menos 3 puntos
  en la menor precisión. Comprobar cada tema por separado.
- Publicar también el resultado con umbral cero. Medir la incertidumbre
  descriptiva de las precisiones y del cambio en el mínimo con 1.999 sorteos
  de pesos exponenciales por actor, multiplicando los dos pesos por pareja
  y compartiéndolos entre métodos. No captura la incertidumbre de entrenar
  el eje ni la dependencia por noticia o nota.

## Regla y periodos

Para cada actor, medir qué fracción de sus relaciones con otros actores del
panel respalda el eje. Usar el saldo de respaldos menos contradicciones
dividido por el número de relaciones más cinco, truncado a cero por abajo.
El puntaje de pareja es la media de dos señales entre −1 y 1.

1. El signo del eje multiplicado por el respaldo de ambos actores.
2. Por cada vecino común del panel sumar +1 si los signos coinciden y −1
   en otro caso. Dividir por el número de vecinos comunes más cinco.

Los cinco casos de saldo cero reducen el peso de historias cortas. Predecir
acuerdo si el puntaje supera el umbral, con el eje para empates. Probar
umbrales de −1 a 1 cada 0,01. Congelar la decisión de validación y volver
a estimar las señales usando solo el bloque inmediatamente anterior a la prueba.

**Chile.** Mantener las exclusiones y el panel del experimento 01.
Elegir el umbral por tema en 2014–17 → 2018–21 y evaluar en 2018–21 →
2022–25. Excluir toda pareja observada desde 2014 antes del bloque objetivo.

**Birdwatch.** [Reconstrucción de Simpson](../fraxanet.md) de enero a junio
de 2021. Validar con enero–febrero → marzo–abril y evaluar con marzo–abril →
mayo–junio. Usar todas las evaluaciones explícitas de versión 1 y conservar
la última por persona y nota dentro del bimestre. Para el objetivo, excluir
tuits con evaluaciones en cualquier bimestre anterior. Una pareja es nueva
si nunca evaluó la misma nota en el historial observado, incluso en un empate.
El signo es la mayoría de coincidencias frente a discrepancias en notas
compartidas del bimestre. Excluir empates del objetivo. Estimar el eje con
votos centrados por nota entre personas con al menos cinco evaluaciones
en el bimestre anterior. No se reservan temas en este contraste.

### Controles añadidos tras observar el primer resultado en Birdwatch

Para saber si hace falta el eje, comparar con dos puntajes sin bandos.
El primero multiplica los votos medios de ambos evaluadores, con cinco
votos de saldo cero por persona. El segundo usa solo la señal de vecinos
comunes. En ambos, resolver empates como acuerdo y elegir el umbral en
marzo–abril maximizando la menor precisión con sensibilidad mínima del
40 % por signo, sin exigir aproximarse al eje. Informar también el umbral
cero. Estos controles son exploratorios y no cambian el criterio principal.

## Resultados en el bloque de prueba

**En Birdwatch se pueden equilibrar las dos precisiones, pero se dejan
escapar más discrepancias.** Si detectar ambos signos importa por igual,
el umbral cero ofrece el mejor acierto balanceado observado en esa muestra.
Para Chile, solo seguridad supera el criterio numérico de mejora y su
intervalo descriptivo incluye el cero.

Cada fracción indica aciertos entre pronósticos de ese signo. La sensibilidad
mide los aciertos entre los casos reales de ese signo. El acierto balanceado
(AB) es el promedio de las dos sensibilidades. El [CSV](01-precision.csv)
incluye los denominadores, intervalos y resultados de validación.

| Prueba y regla | Precisión en acuerdos | Precisión en conflictos | Sensibilidad + / − | AB |
|---|---:|---:|---:|---:|
| Pensiones · eje y regla elegida | 94/250 (37,6 %) | 219/273 (80,2 %) | 63,5 / 58,4 % | 61,0 % |
| Seguridad · eje | 75/198 (37,9 %) | 173/220 (78,6 %) | 61,5 / 58,4 % | 60,0 % |
| Seguridad · umbral 0,07 | 69/167 (41,3 %) | 198/251 (78,9 %) | 56,6 / 66,9 % | 61,7 % |
| Birdwatch · eje | 1.676/2.122 (79,0 %) | 966/1.676 (57,6 %) | 70,2 / 68,4 % | 69,3 % |
| Birdwatch · umbral −0,15 | 2.163/2.802 (77,2 %) | 773/996 (77,6 %) | 90,7 / 54,7 % | 72,7 % |
| Birdwatch · umbral 0 | 1.995/2.416 (82,6 %) | 991/1.382 (71,7 %) | 83,6 / 70,2 % | 76,9 % |

### ¿Qué cambia en Chile?

En pensiones, 148 de 523 parejas puntuadas registran acuerdo (28,3 %).
Validación conservó el eje. Hay pronóstico para 523 de 1.489 parejas nuevas
(35,1 %). En seguridad hay 122 acuerdos de 418 parejas puntuadas (29,2 %)
y cobertura de 418/801 (52,2 %). El ajuste evita 25 falsos acuerdos y
pierde seis acuerdos verdaderos. La menor precisión mejora 3,4 puntos
con intervalo descriptivo del 95 % de −2,4 a +9,1. Se necesita otro periodo
para saber si la mejora se sostiene.

### ¿Qué cambia en Birdwatch?

Se puntúan **3.798 de 105.446 parejas nuevas (3,6 %)**. El requisito de
cinco evaluaciones previas deja 4.068 parejas y la necesidad de asignar
ambos actores a un bando deja 3.798. Hay 2.386 coincidencias y 1.412
discrepancias. El signo minoritario cambia respecto de Chile.

- Con el umbral elegido en validación, la menor precisión aumenta
  19,6 puntos (intervalo descriptivo del 95 % de +10,1 a +25,0).
  Los falsos pronósticos de conflicto bajan de 710 a 223. También se
  detectan 193 conflictos reales menos.
- Con umbral cero, la menor precisión mejora 14,1 puntos (+7,9 a +20,5).
  Se detectan 991 conflictos reales, 218 más que con el umbral elegido.
  Recomendamos contrastar ambas reglas en un periodo independiente.
- En los controles posteriores con umbrales elegidos en validación,
  las tendencias individuales alcanzan 62,4 % y 36,5 % de precisión.
  Los vecinos comunes por sí solos alcanzan 74,7 % y 76,0 %. Gran parte
  del resultado se puede obtener sin estimar bandos. Falta aislar la
  contribución del eje en otra muestra.

### Alcance para los datos de Fraxanet y colaboradores

El archivo histórico de Birdwatch preservado por Simpson permite una
prueba temporal independiente sobre coincidencia de evaluadores.
Compartir una opinión sobre una nota difiere de interactuar directamente.
Estos porcentajes no son estimaciones del estudio de
[Fraxanet y colaboradores](https://doi.org/10.1093/pnasnexus/pgae276)
ni demuestran transferencia entre temas.

Para [DerStandard](https://doi.org/10.82201/RVQGUG) se necesitan las
tablas de votos con identificadores persistentes y comentarios.
Las figuras agregadas y los promedios por hilo de la
[PR 40](https://github.com/bpalas/signed-networks-cleavages/pull/40)
no permiten reconstruir la precisión de parejas inéditas. El archivo
completo no estuvo accesible en esta ejecución.

Proponemos validar de enero–marzo a abril–junio de 2019 y evaluar de
abril–junio a julio–septiembre. Fijar el panel con datos del trimestre
anterior, conservar los identificadores originales al cruzar trimestres,
excluir artículos ya vistos y descartar parejas que hayan votado sobre
un mismo comentario desde 2013. Medir coincidencia entre votantes,
separada del voto de un lector hacia un autor. Los votos heredan el mes
del comentario. Sin fecha individual de voto solo se puede evaluar la
transferencia entre cohortes de comentarios, con posible solapamiento
temporal de las votaciones.

## Reproducción

Ejecutar desde la raíz con el paquete instalado y la red pública de Chile disponible.

```bash
python -m scripts.c2_balance --path ../signed-cleavage-chile/data/mart/signed_network.parquet > resultados.csv
python -m pytest tests/test_c2_balance.py
```

La primera ejecución descarga los dos TSV de Birdwatch y verifica sus
sumas de comprobación. Solo se publica información agregada. En el CSV,
`end` es el año inicial del bloque objetivo en Chile. En Birdwatch,
1 indica marzo–abril y 2 mayo–junio. `selected` corresponde a la decisión
congelada, con umbral vacío cuando se conserva el eje. `gain` es la
diferencia de la menor precisión frente al eje, en proporciones.
`passes` indica si la fila alcanza el criterio numérico en ese bloque.
Solo `selected` en `test` decide el contraste principal.

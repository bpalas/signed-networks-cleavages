# DerStandard · ¿Persisten los bandos de 2019?

> **Actualización.** El informe paralelo del experimento 09 indica que ya se
> abrieron los [períodos reservados](derstandard-history.md). Los resultados que
> siguen llegan hasta marzo de 2022. Aquí no se reprodujo el análisis paralelo.

## Protocolo fijado antes de calcular aciertos

Escrito el 23 de diciembre de 2026, después del [piloto y su réplica](derstandard-pilot.md)
y de examinar solo la cobertura de los trimestres nuevos. Contrasta C2.

**Pregunta.** ¿La partición de enero–marzo de 2019, sin volver a estimarla,
predice coincidencias posteriores en temas que tampoco vio en su origen?

**Trimestres.** Abril–junio, julio–septiembre y octubre–diciembre de 2019, y
enero–marzo de 2020, 2021 y 2022. Son retrasos de 1, 2, 3, 4, 8 y 12 trimestres.
Abril–junio de 2019 ya se usó en la réplica, pero no con la partición congelada.

**Partición congelada.** Las dos del piloto, una por par reservado: `inland` e
`international`, y `sport` y `web`. Cada una se evalúa en sus temas reservados.

**Personas.** Las que cumplen la regla del panel (20 votos en cada uno de los seis
temas) en el trimestre de origen y en el evaluado.

| Trimestre evaluado | 2019 T2 | 2019 T3 | 2019 T4 | 2020 T1 | 2021 T1 | 2022 T1 |
|---|---:|---:|---:|---:|---:|---:|
| Personas en común | 1.277 | 928 | 981 | 941 | 702 | 741 |
| Parejas sin comentario común en el origen | 78.352 | 37.033 | 41.831 | 38.619 | 22.628 | 23.078 |

**Medida, nulo y criterio.** Los del piloto: acierto balanceado por comentario, igual
peso por hilo, márgenes fijos y las tres condiciones (p ajustado ≤ 0,05, ventaja
de al menos 2 puntos en ambos temas y acierto mayor que la regla de frecuencias).
La regla usa las tasas del trimestre de origen. Holm sobre 12 contrastes, dos pares por
seis trimestres. Hay evidencia de **persistencia** hasta el último trimestre tal
que ese y todos los anteriores superan el criterio.

**¿Se pierde algo al no actualizar?** Estimar también la partición del trimestre
evaluado, con sus cuatro temas de entrenamiento y su panel completo. Comparar ambas en las
mismas personas y comentarios. Informar la diferencia con intervalo del 95 % por
remuestreo de artículos.

**¿Cambian de bando las personas?** Dos particiones difieren también por error de
estimación. Dividir los artículos de cada trimestre en dos mitades y estimar una
partición en cada una. Comparar la coincidencia de bando entre mitades del mismo
trimestre con la coincidencia entre mitades de trimestres distintos, con igual
cantidad aproximada de datos. Si son parecidas, no hay cambio detectable.

**Parejas nuevas.** Repetir la persona no equivale a repetir la pareja. Puntuar solo
parejas sin ningún comentario votado en común en el origen, en cualquiera de los seis temas.
Agrupar todas las observaciones pareja–comentario y promediar el acierto en
coincidencias y en discrepancias. Contrastar con 1.999 permutaciones de bandos
dentro de estratos de tasa negativa (quintos) y actividad (cuartos) del origen, con
Holm sobre las 24 celdas. Pueden haber coincidido antes de 2019.

**Composición.** Repetir el acierto en las 308 personas presentes en los siete
trimestres. Descriptivo.

**Lectura prevista.**

- *Persistencia.* Se cumple el criterio, la partición actual mejora poco y la coincidencia
  entre trimestres se acerca a la de las mitades del mismo trimestre.
- *Reorganización.* La partición actual predice y la congelada deja de hacerlo.
- *Disolución.* Dejan de predecir ambas.

La permanencia en el panel selecciona a personas constantes en su actividad. El
resultado no describe a quienes dejan el foro.

## Resultado

**Los bandos persisten, y se desgastan.** La partición de enero–marzo de 2019
sigue prediciendo política nacional e internacional tres años después. El par
`sport` y `web` cumple el criterio hasta enero–marzo de 2020. En 2021 falla por
poco (1,9 puntos en `sport`, con un mínimo de 2). En 2022 vuelve a cumplirlo,
pero la regla exige que también lo cumplan todos los anteriores.

Ventaja de la partición congelada sobre el nulo, en puntos. El p ajustado es
0,012 en los doce contrastes, el mínimo posible.

| Trimestre | `inland` | `international` | `web` | `sport` | ¿Pasa política? | ¿Pasa `sport` y `web`? |
|---|---:|---:|---:|---:|---|---|
| 2019 T2 | 25,2 | 14,1 | 8,8 | 4,6 | sí | sí |
| 2019 T3 | 22,1 | 14,0 | 7,7 | 3,2 | sí | sí |
| 2019 T4 | 18,7 | 12,2 | 8,1 | 3,8 | sí | sí |
| 2020 T1 | 17,6 | 13,1 | 4,8 | 2,1 | sí | sí |
| 2021 T1 | 11,4 | 9,4 | 5,3 | 1,9 | sí | **no** |
| 2022 T1 | 10,9 | 7,1 | 3,9 | 2,7 | sí | sí |

La ventaja en `inland` cae a menos de la mitad entre 2019 y 2022. La regla de
frecuencias queda siempre por debajo de la partición.

### ¿Se pierde algo al no actualizar?

Hasta 2020, muy poco. Mejora en puntos al volver a estimar la partición con los
datos del propio trimestre, en las mismas personas y comentarios (IC 95 %):

| Trimestre | `inland` | `international` | `web` | `sport` |
|---|---:|---:|---:|---:|
| 2019 T2 | 2,1 (1,7 a 2,5) | −0,4 (−1,1 a 0,2) | 0,3 (−0,4 a 1,0) | 0,0 (−0,3 a 0,4) |
| 2019 T3 | 1,7 (1,2 a 2,3) | 0,0 (−0,5 a 0,7) | 1,1 (0,2 a 2,1) | −0,3 (−0,8 a 0,4) |
| 2019 T4 | −2,3 (−3,4 a −1,4) | −1,2 (−1,9 a −0,5) | 0,7 (0,2 a 1,2) | 0,1 (−0,3 a 0,5) |
| 2020 T1 | −0,1 (−0,6 a 0,5) | −1,7 (−2,3 a −1,1) | −0,1 (−1,0 a 0,8) | 0,5 (−0,3 a 1,3) |
| 2021 T1 | −1,3 (−2,9 a 0,6) | 4,7 (2,5 a 7,0) | 2,5 (1,2 a 3,8) | 1,2 (0,0 a 2,3) |
| 2022 T1 | 7,4 (4,8 a 10,0) | 6,2 (4,2 a 8,2) | 5,1 (3,0 a 7,1) | 3,7 (2,1 a 5,6) |

En algunos casos de 2019 y 2020 la congelada acierta más. En 2022 actualizar
mejora los cuatro temas, entre 3,7 y 7,4 puntos.

### ¿Cambian de bando las personas?

Porcentaje de personas en el mismo bando al comparar particiones de medio
trimestre. «Mismo» mide el error de estimación y «entre» añade el paso del tiempo.

| Trimestre | Política, mismo | Política, entre | `sport` y `web`, mismo | `sport` y `web`, entre |
|---|---:|---:|---:|---:|
| 2019 T2 | 89,5 | 88,7 | 91,6 | 90,6 |
| 2019 T3 | 89,1 | 88,1 | 92,0 | 90,0 |
| 2019 T4 | 88,5 | 87,4 | 92,5 | 91,5 |
| 2020 T1 | 86,0 | 84,2 | 91,7 | 87,8 |
| 2021 T1 | 84,0 | 74,9 | 90,8 | 83,1 |
| 2022 T1 | 86,8 | 75,6 | 89,6 | 77,1 |

Durante 2019 la diferencia es de uno a dos puntos. Llega a 9,1 y 7,7 en 2021 y a
11,3 y 12,5 en 2022. Hay cambios de bando más allá del error de estimación, pero
la mayoría de las personas conserva el suyo.

### ¿Basta recordar parejas?

No. En parejas que no votaron ningún comentario en común en el origen el acierto sigue por
encima del 50 % esperado. Supera el control en 23 de 24 celdas tras Holm. La
excepción es `sport` en 2021 (p ajustado 0,081).

| Trimestre | `inland` | `international` | `web` | `sport` |
|---|---:|---:|---:|---:|
| 2019 T2 | 71,5 | 64,0 | 62,3 | 55,0 |
| 2019 T3 | 70,4 | 64,1 | 60,8 | 52,2 |
| 2019 T4 | 66,4 | 63,5 | 59,4 | 54,5 |
| 2020 T1 | 63,1 | 63,1 | 57,7 | 52,9 |
| 2021 T1 | 65,1 | 63,9 | 57,1 | 51,8 |
| 2022 T1 | 61,9 | 57,2 | 55,6 | 54,8 |

Son entre 3.601 y 26.947 parejas por celda. Este control permuta bandos dentro de estratos y es
menos estricto que el de márgenes fijos.

### ¿Es un efecto de la composición?

No del todo. En las 308 personas presentes en los siete trimestres, el acierto en
`inland` también baja, de 78,6 % a 64,1 %, mientras la partición
actual pasa de 80,8 % a 73,2 %.

## Qué se puede concluir

> Conclusión de los seis primeros trimestres. La [ampliación](#ampliación-a-todos-los-trimestres-de-2020-y-2021)
> la corrige: el cambio desde 2021 no es un desgaste continuo.

Según la lectura prevista, hay **persistencia** entre 2019 y principios de 2020.
Para 2021 y 2022 el patrón es intermedio: el eje antiguo aún predice, la
partición actual lo hace mejor (salvo en `inland` en 2021) y parte de las personas cambia de bando. Es una
reorganización parcial, no una disolución.

Límites:

- Quedan entre 702 y 1.277 personas, todas muy activas durante años. Quien deja
  el foro puede comportarse de otra manera.
- No hay trimestres intermedios entre enero–marzo de 2020, 2021 y 2022, así que no se
  puede fechar el cambio ni atribuirlo a la pandemia o a otro suceso.
- La agenda de cada tema también cambia. Parte de la caída puede venir de qué se
  discute y no de quién está en cada bando.
- Un solo origen. Falta repetir con otros trimestres de partida.

**Siguiente contraste.** Completar todos los trimestres de 2020 y 2021 y repetir con
orígenes distintos, para separar un desgaste gradual de un quiebre.

## Ampliación a todos los trimestres de 2020 y 2021

### Protocolo fijado antes de calcular aciertos

Escrito después de ver los resultados anteriores. Añade abril–diciembre de 2020 y de
2021, seis trimestres sin examinar. Con ellos la serie es continua, de enero de
2019 a marzo de 2022 (13 trimestres). Al redactar el protocolo, abril–diciembre
de 2022 y 2013–2018 seguían reservados.

**Partición congelada.** Mismo procedimiento y criterio, con Holm sobre los 12
contrastes nuevos. No se recalculan los p anteriores.

**¿Desgaste gradual o quiebre?** Con un solo origen, el retraso y la fecha se
confunden. Por eso se comparan todas las parejas de trimestres.

- Estimar dos particiones por trimestre, una por mitad de los artículos, con los
  temas de entrenamiento de cada par reservado.
- Para cada pareja de trimestres, *cambio* es la coincidencia de bando entre mitades del
  mismo trimestre menos la coincidencia entre mitades de trimestres distintos, en
  las personas comunes. Descuenta el error de estimación.
- Ajustar el cambio con un efecto libre por retraso y un término que vale uno si la
  pareja cruza la fecha τ. El coeficiente es el cambio adicional por cruzar τ a
  igual retraso. Probar las 10 fechas con al menos dos trimestres a cada lado.
- Incertidumbre con 1.000 remuestreos de personas y bandas simultáneas del 95 %
  sobre las fechas, por separado en cada par reservado.

**Lectura prevista.** Hay indicio de *quiebre* en la fecha de mayor coeficiente si
este alcanza 2 puntos y su banda excluye el cero. Si ninguna fecha cumple, los datos
son compatibles con un *desgaste gradual*. Varias fechas contiguas que cumplen
indican un período de cambio más rápido y no una fecha precisa. Los cambios entre
trimestres consecutivos se informan para distinguirlo. Ningún resultado identifica la causa.

### Resultado

**No es un desgaste gradual.** Los bandos se apartan de 2019 en el invierno de
2020–2021, vuelven a acercarse en primavera y se apartan más desde octubre de
2021. El primer desvío se concentra en los artículos sobre coronavirus. El
segundo se mantiene sin ellos.

**La partición de 2019 predice en los seis trimestres añadidos.** Los 12 contrastes
superan el criterio (p ajustado 0,012, el mínimo posible). En la serie completa
solo queda fuera `sport` y `web` en enero–marzo de 2021. Ventaja sobre el nulo, en puntos:

| Trimestre | `inland` | `international` | `web` | `sport` |
|---|---:|---:|---:|---:|
| 2020 T2 | 14,1 | 13,3 | 5,5 | 3,4 |
| 2020 T3 | 17,2 | 15,4 | 8,0 | 3,0 |
| 2020 T4 | 11,7 | 11,7 | 4,9 | 2,7 |
| 2021 T2 | 15,5 | 13,1 | 3,9 | 3,6 |
| 2021 T3 | 19,7 | 12,8 | 4,6 | 3,0 |
| 2021 T4 | 12,4 | 12,6 | 2,7 | 3,1 |

En parejas nuevas supera el control en 22 de 24 celdas. Las excepciones son
`sport` en 2020 T4 y 2021 T4 (p ajustado 0,127 y 0,055).

**Quiebre.** El mayor coeficiente está en octubre de 2021 en los dos pares, 4,6
y 5,0 puntos, con bandas que excluyen el cero. Según la lectura prevista hay indicio
de quiebre en esa fecha. También cumplen fechas cercanas, así que es un período
de cambio más rápido, no un día. Quedan solo dos trimestres después, y no se
sabe si el cambio dura.

### Exploración posterior · ¿Es la pandemia?

Añadida **después** de ver que los trimestres con más votos en artículos de coronavirus
eran los más distintos de 2019. Se repitió el análisis sin los artículos con esa etiqueta
en el entrenamiento. Cambio de bandos respecto a enero–marzo de 2019, en puntos,
una vez descontado el error de estimación:

| Trimestre | Política | Política, sin coronavirus | `sport` y `web` | `sport` y `web`, sin coronavirus |
|---|---:|---:|---:|---:|
| 2019 T2 | 0,8 | 0,8 | 2,1 | 2,1 |
| 2019 T3 | 1,2 | 1,2 | 3,1 | 3,1 |
| 2019 T4 | 1,6 | 1,6 | 1,6 | 1,6 |
| 2020 T1 | 1,9 | 1,8 | 4,0 | 3,7 |
| 2020 T2 | 1,7 | 2,5 | 5,7 | 4,5 |
| 2020 T3 | 4,0 | 2,2 | 2,8 | 2,8 |
| 2020 T4 | 7,4 | 2,7 | 5,1 | 3,7 |
| 2021 T1 | 10,8 | 4,2 | 8,2 | 4,9 |
| 2021 T2 | 3,8 | 3,8 | 4,8 | 3,6 |
| 2021 T3 | 6,9 | 4,8 | 5,5 | 4,2 |
| 2021 T4 | 16,0 | 11,8 | 12,4 | 8,2 |
| 2022 T1 | 11,7 | 10,1 | 13,6 | 9,4 |

Cambio adicional por cruzar cada fecha, con banda simultánea del 95 %. ✓ marca las que
cumplen el criterio de quiebre. Las cuatro fechas anteriores tienen coeficientes negativos.

| Desde | Política | Política, sin coronavirus | `sport` y `web` | `sport` y `web`, sin coronavirus |
|---|---:|---:|---:|---:|
| 2020 T3 | 0,8 (−0,4 a 2,0) | −1,1 (−2,1 a −0,2) | 1,4 (0,2 a 2,6) | −0,5 (−1,5 a 0,5) |
| 2020 T4 | 2,9 (1,7 a 4,2) ✓ | 0,5 (−0,4 a 1,5) | 2,2 (1,1 a 3,3) ✓ | 0,7 (−0,2 a 1,6) |
| 2021 T1 | 2,4 (1,2 a 3,5) ✓ | 1,2 (0,3 a 2,1) | 1,6 (0,6 a 2,5) | 0,5 (−0,4 a 1,5) |
| 2021 T2 | 0,9 (−0,2 a 2,0) | 1,4 (0,5 a 2,4) | 0,7 (−0,3 a 1,7) | 0,9 (−0,0 a 1,9) |
| 2021 T3 | 3,2 (2,0 a 4,4) ✓ | 2,8 (1,7 a 4,0) ✓ | 3,1 (2,0 a 4,3) ✓ | 2,6 (1,5 a 3,8) ✓ |
| 2021 T4 | 4,6 (3,1 a 6,0) ✓ | 4,2 (2,7 a 5,7) ✓ | 5,0 (3,5 a 6,5) ✓ | 4,0 (2,6 a 5,5) ✓ |

En enero–marzo de 2021 el cambio en política baja de 10,8 a 4,2 puntos al quitar esos
artículos. Una explicación es que la pandemia dividió al foro por una línea en parte
distinta, sin que la mayoría cambiara de bando en los demás asuntos. En octubre–diciembre de 2021
quedan 11,8 de 16,0 puntos. Ese cambio va más allá de los artículos etiquetados.

### Qué cambia en la conclusión

La primera tanda de trimestres sugería un desgaste desde 2021. Con la serie completa la
lectura es otra. Los bandos de 2019 son estables hasta mediados de 2020 y siguen
siendo útiles hasta 2022. La pandemia se superpone como una división distinta y a
finales de 2021 aparece un cambio más amplio.

- La etiqueta no recoge toda la conversación sobre la pandemia. Puede haberla en artículos
  de política o economía, y explicar parte de lo que queda a finales de 2021.
- El segundo cambio está al borde de la serie, donde hay menos comparaciones.
- El remuestreo de personas mantiene fijas las particiones y los artículos. Las bandas
  son por tanto algo optimistas.
- El control con un desgaste constante y simulado da pocas falsas alarmas.
  Una [prueba posterior](derstandard-memory.md) mostró que una aceleración
  gradual también puede activar el detector a fines de 2021.

**Alcance.** El [plan de abril–diciembre de 2022](derstandard-history.md)
evaluaba si los bandos de 2019 seguían prediciendo coincidencias. Saber cuánto
duró el cambio de fines de 2021 requiere comparar también los bandos de los
trimestres posteriores. Esta serie deja abierta esa pregunta.

## Reproducción

Requiere Julia y el zip descargado. Tarda unos cinco minutos la primera vez y tres después.

```bash
.venv/bin/python -m scripts.fetch_derstandard
OPENBLAS_NUM_THREADS=4 .venv/bin/python -m scripts.derstandard_persistence
OPENBLAS_NUM_THREADS=4 .venv/bin/python -m scripts.derstandard_persistence --extra
OPENBLAS_NUM_THREADS=4 .venv/bin/python -m scripts.derstandard_breaks
OPENBLAS_NUM_THREADS=4 .venv/bin/python -m scripts.derstandard_breaks --without-pandemic
```

Tablas: [primeros seis trimestres](derstandard-persistence.csv), [trimestres añadidos](derstandard-persistence-extra.csv),
[fechas](derstandard-breaks.csv) y [cambios entre trimestres](derstandard-changes.csv), y las dos últimas sin
coronavirus ([fechas](derstandard-breaks-without-pandemic.csv), [cambios](derstandard-changes-without-pandemic.csv)).

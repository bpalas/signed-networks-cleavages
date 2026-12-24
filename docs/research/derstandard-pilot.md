# DerStandard · ¿Una partición predice dos temas reservados?

## Protocolo fijado antes de calcular aciertos

Escrito el 23 de diciembre de 2026. Antes solo se examinó la cobertura: número
de votos, votantes y comentarios por tema. Contrasta C1 y repite en una muestra
nueva la [prueba conjunta](joint.md) que ningún par superó en Birdwatch.

**Datos.** [Foros de DerStandard](https://doi.org/10.82201/RVQGUG), comentarios de
enero a marzo de 2019. Los votos carecen de fecha propia y heredan el mes de su
comentario. Quitar votos y comentarios repetidos y votos sin votante. La capa
es `Topic_1` del artículo. Cada artículo tiene un solo tema y cada hilo
un solo artículo, por lo que reservar un tema excluye hilos completos.
Abril a junio de 2019 queda reservado como réplica.

**Panel.** Personas con al menos 20 votos en cada uno de seis temas: `inland`,
`international`, `panorama`, `wirtschaft`, `sport` y `web`. La regla usa
participación en los temas reservados, sin mirar el sentido del voto. Son 1.976
votantes muy activos y las conclusiones se limitan a ellos.

**Predicción.** Consenso de proyectores sobre los cuatro temas de entrenamiento,
con igual peso por tema, como en las pruebas anteriores. Una sola partición por
par reservado, sin ajustar nada en los temas de prueba.

| Contraste | Temas reservados | Entrenamiento |
|---|---|---|
| Principal | `inland`, `international` | `panorama`, `wirtschaft`, `sport`, `web` |
| Menos político | `sport`, `web` | `inland`, `international`, `panorama`, `wirtschaft` |

**Medida.** Acierto balanceado de pares en cada comentario con al menos tres
votantes del panel y ambos signos. La unidad de discusión es el hilo: cada hilo
pesa igual y su peso se reparte entre sus comentarios.

**Nulo.** Matrices con los mismos totales por votante y por comentario dentro del
tema, y la misma máscara de ausencias. Con miles de comentarios los
intercambios entre pares de comentarios casi nunca mueven votos. Se intercambian
entre pares de votantes, que conservan los mismos márgenes. Trayectoria
reversible de 1.000 posiciones separadas por 20 rondas de tantos pares como
votantes, con el dato en una posición al azar.

**Criterio.** El p conjunto es el mayor de los dos temas, con Holm sobre los
dos contrastes. Un contraste se supera si se cumplen las tres condiciones:

1. p ajustado ≤ 0,05.
2. Ventaja sobre el nulo de al menos 2 puntos en ambos temas. Con esta muestra
   una ventaja trivial también sería significativa.
3. Acierto mayor que el de la regla de frecuencias en ambos temas.

**Frecuencias individuales.** Dos comparaciones:

- *Regla de frecuencias.* Dividir a los votantes por su proporción de votos
  negativos en entrenamiento, con los mismos tamaños de bando y 100 desempates.
- *Votos individuales.* Regresión logística del voto con la tasa negativa del
  votante en entrenamiento y la del comentario sin contar ese voto. El modelo
  ampliado añade el lado del votante por el voto medio de los demás según su lado,
  descontada la tasa de cada uno. Ajustar en un tema reservado y evaluar en el otro,
  con todos los comentarios de tres o más votos del panel, también los unánimes.
  Informar la mejora de pérdida logarítmica y de AUC.

**Sensibilidad y diagnóstico**, sin valor confirmatorio:

- Igual peso por comentario.
- Solo comentarios de autores sin votos del panel en entrenamiento, para separar
  bandos de simpatías por autores concretos.
- Partición aprendida en la mitad de los artículos del propio tema y evaluada
  en la otra mitad, junto a la partición externa en esos mismos comentarios.
- Mayor cambio del acierto al invertir el bando de una sola persona.
- Intervalo del 95 % de la ventaja con 1.000 remuestreos de artículos.

**Lectura prevista.** Si solo pasa el contraste principal, hay un eje compartido
entre asuntos políticos. Si pasan ambos, el eje va más allá de ellos o refleja
rasgos generales del votante. Si falla el principal y la partición del propio
tema acierta, favorece conflictos cruzados. Nada de esto prueba persistencia.

## Resultado

**Los dos contrastes superan el criterio.** Una partición aprendida en otros
cuatro temas predice quién coincide con quién en los dos reservados. La señal
es fuerte en política nacional y débil en deportes. El p conjunto alcanza el
mínimo posible (0,001, ajustado 0,002), así que la magnitud informa más que el p.

| Tema reservado | Comentarios | Acierto | Nulo | Ventaja en puntos (IC 95 %) | Regla de frecuencias |
|---|---:|---:|---:|---:|---:|
| `inland` | 42.583 | 81,8 % | 56,2 % | 25,7 (24,6–26,6) | 49,9 % |
| `international` | 28.104 | 69,4 % | 54,1 % | 15,3 (13,9–16,8) | 50,1 % |
| `web` | 13.302 | 65,6 % | 55,0 % | 10,7 (8,3–12,7) | 54,0 % |
| `sport` | 11.792 | 55,8 % | 52,1 % | 3,8 (3,0–4,5) | 54,4 % |

Los bandos tienen 833 y 1.143 personas en el contraste principal, y 799 y 1.177
en el otro. El intervalo remuestrea artículos con la partición fija. No recoge la
incertidumbre de estimarla.

**Votos individuales.** El modelo parte de la tasa del votante y la del comentario.
Añadir los bandos mejora la predicción en tres temas. En deportes no mejora.

| Tema evaluado | Votos | Pérdida, solo frecuencias | Con bandos | Mejora (IC 95 %) | AUC |
|---|---:|---:|---:|---:|---:|
| `inland` | 816.166 | 0,290 | 0,178 | 0,112 (0,103–0,122) | 0,919 → 0,969 |
| `international` | 472.103 | 0,313 | 0,265 | 0,048 (0,033–0,065) | 0,918 → 0,943 |
| `web` | 374.205 | 0,197 | 0,175 | 0,022 (0,016–0,029) | 0,950 → 0,959 |
| `sport` | 314.960 | 0,202 | 0,204 | −0,001 (−0,005–0,002) | 0,951 → 0,951 |

**Frente a la división propia de cada tema.** Sobre los mismos comentarios, la
partición externa iguala a la aprendida en el propio tema en `web` (64,7 y 64,4 %)
y `sport` (55,7 y 55,1 %), y queda algo por debajo en `inland` (82,7 y 83,7 %) e
`international` (68,9 y 73,2 %). El 82 % de las personas cae en el mismo bando
en `international` y el 89 % en `inland`. Asuntos internacionales conserva una
parte de división propia. Deportes divide poco, también con su propia partición.

## Sensibilidad

- **Peso por comentario.** Ventajas de 27,0, 16,2, 12,5 y 4,3 puntos en el orden
  de la primera tabla. No cambian la lectura.
- **Autores nuevos.** 22,8, 14,3, 7,2 y 2,6 puntos. Son solo entre 346 y 735
  comentarios por tema, porque casi todos los autores ya aparecían en entrenamiento.
- **Influencia individual.** Invertir a una sola persona cambia el acierto hasta
  2,2 puntos. El votante más activo aporta 15.698 votos en `international`.
- **Sin el 5 % más activo**, añadido *después* de ver ese dato. Quedan 1.877
  votantes, la partición se vuelve a estimar y las ventajas son 22,4, 12,3, 8,9 y
  3,1 puntos. Ambos contrastes siguen superando el criterio.
- **Mezcla del nulo**, revisada *después*. La trayectoria se aleja despacio del
  dato, lo que infla la media del nulo. A más de 200 posiciones la referencia baja a
  54,5, 52,9, 53,9 y 51,7 %. El p sigue siendo válido y las ventajas publicadas
  son conservadoras.

## Qué se puede concluir

A favor de C1: en este panel hay un eje compartido que no se explica por la
propensión de cada persona a votar en negativo. Según la lectura prevista, el eje
alcanza también temas menos políticos, con mucha menos fuerza en deportes.

Límites:

- El panel reúne a 1.976 personas muy activas en los seis temas, no al foro.
- `panorama`, `wirtschaft` y `web` también contienen noticias políticas. Falta
  comprobar si la señal de `web` procede de ellas, usando las etiquetas finas.
- La partición puede reflejar simpatías entre usuarios además de posiciones. La
  prueba con autores nuevos apunta en contra, con pocos comentarios.
- Son dos trimestres analizados por separado. No informan sobre persistencia (C2) ni anclaje externo (Cl4).

**Siguiente contraste.** Tras la [réplica](#réplica-en-abriljunio-de-2019), congelar
la partición de enero–marzo y evaluarla en los trimestres siguientes, para C2.

## Réplica en abril–junio de 2019

**Fijado antes de ejecutarla.** Mismo código, temas, umbrales y semillas. El panel
y las particiones se estiman de nuevo solo con este trimestre. Cada contraste
se replica si vuelve a cumplir las tres condiciones, con Holm sobre los dos.
Se repite también la sensibilidad sin el 5 % más activo. El trimestre incluye
el caso Ibiza y las elecciones europeas, así que una diferencia de magnitud
no se puede atribuir solo al azar. Es una réplica temporal en la misma
plataforma y con muchas de las mismas personas, no una muestra independiente.

**Resultado: ambos contrastes se replican** (p ajustado 0,002, el mínimo posible).
El panel tiene 1.995 personas y 3,9 millones de votos. 1.277 ya estaban en el anterior.

| Tema reservado | Acierto | Nulo | Ventaja (IC 95 %) | Ventaja en enero–marzo | Regla de frecuencias |
|---|---:|---:|---:|---:|---:|
| `inland` | 81,1 % | 56,5 % | 24,6 (23,7–25,4) | 25,7 | 50,3 % |
| `international` | 67,8 % | 54,5 % | 13,3 (11,8–14,7) | 15,3 | 50,5 % |
| `web` | 63,2 % | 55,3 % | 7,9 (6,0–9,5) | 10,7 | 55,6 % |
| `sport` | 55,7 % | 51,5 % | 4,1 (2,6–5,8) | 3,8 | 53,5 % |

- **Votos individuales.** Los bandos vuelven a mejorar la pérdida en `inland`
  (0,097), `international` (0,045) y `web` (0,017). En `sport` la mejora es de
  0,005 y su intervalo incluye el cero (−0,002 a 0,015), como en el piloto.
- **Sin el 5 % más activo.** Ventajas de 20,8, 11,7, 6,5 y 3,3 puntos. Ambos
  contrastes siguen superando el criterio.
- **Autores nuevos.** 23,5, 10,8, 4,7 y 3,0 puntos, con entre 288 y 1.006
  comentarios por tema.

El orden de los cuatro temas es el mismo en los dos trimestres. Dos particiones
estimadas por separado dan resultados parecidos, pero eso no mide si las mismas
personas conservan su bando.

## Reproducción

Requiere Julia. La descarga ocupa 6,5 GB y el análisis tarda unos dos minutos.
Los votos y las particiones individuales quedan en `results/`, fuera de Git.

```bash
.venv/bin/python -m scripts.fetch_derstandard
.venv/bin/python -m scripts.derstandard_transfer
.venv/bin/python -m scripts.derstandard_transfer --drop-active 0.05
.venv/bin/python -m scripts.derstandard_transfer --months 04_19 05_19 06_19 --name derstandard-replica
.venv/bin/python -m scripts.derstandard_transfer --months 04_19 05_19 06_19 --name derstandard-replica --drop-active 0.05
```

Tablas completas: [pares](derstandard-pilot.csv), [votos individuales](derstandard-pilot-votes.csv)
y las mismas [sin](derstandard-pilot-less-active.csv) [los más activos](derstandard-pilot-less-active-votes.csv).
De la réplica: [pares](derstandard-replica.csv), [votos individuales](derstandard-replica-votes.csv)
y las mismas [sin](derstandard-replica-less-active.csv) [los más activos](derstandard-replica-less-active-votes.csv).

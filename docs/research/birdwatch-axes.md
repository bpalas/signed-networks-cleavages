# ¿Hace falta un segundo eje en Birdwatch?

Ensayo exploratorio, 28 de diciembre de 2026. Contrasta en nuestros datos lo que
[Andreou y Sirivianos](https://arxiv.org/abs/2609.21496) reportan para Community
Notes en 2026. El semestre y los temas [ya se habían explorado](fraxanet.md) con
un solo eje, así que nada de esto es confirmatorio.

## Protocolo fijado antes de calcular aciertos

Solo se había mirado la cobertura (votos, personas y notas por tema).

**Datos.** Birdwatch, enero a junio de 2021, voto `agree` o `disagree`. Se
entrena con todas las notas, incluidas las que no tienen tema. Quedan personas
con 10 o más votos y notas con 5 o más, repitiendo el filtro hasta que se
estabiliza. Al reservar un tema se quitan todos los tuits con alguna nota que lo
mencione, aunque mencione también otro.

**Modelo.** Voto (0 o 1) = media + persona + nota + producto de posiciones, con K
ejes y regularización cuadrática. La regularización se elige para cada K dentro
del entrenamiento.

1. **¿Cuántos ejes?** Validación cruzada en 5 partes, K de 0 a 3. Medida: baja
   del error cuadrático medio (ECM) al pasar de K a K+1. Intervalos al 95 %
   remuestreando notas y, aparte, personas. Control: votos barajados.
2. **¿Transfiere el segundo eje?** La prueba del artículo. Se congelan las
   personas sin el tema. Cada nota del tema con 4 o más votos se ajusta con una
   mitad y se predice la otra. Control: permutar el segundo eje entre personas.
   Un tema pasa si p de Holm ≤ 0,05 y además mejora al mejor eje único.
3. **¿Mejora nuestro pronóstico?** Coincidencia entre dos personas según el signo
   del producto de sus posiciones, sin usar ningún voto del tema. Acierto
   balanceado por nota, con dos ejes menos con uno. Intervalo remuestreando notas.

**Potencia.** Votos simulados sobre las mismas parejas persona-nota, con el
segundo eje a 0, 0,5, 0,86 y 1 veces el primero. 0,86 es la razón del artículo
(619/717). La fuerza del primero se calibra con la mejora observada de K=0 a K=1.

**Lectura.** El segundo eje tiene apoyo si ambos intervalos de la parte 1
excluyen cero y pasan al menos dos temas en la parte 2. Si no aparece y la
potencia a razón 0,86 es menor que 80 %, el resultado es **indeterminado**, no
evidencia de un solo eje.

## Cambios después de la primera corrida

La primera corrida ya había mostrado resultados reales. Se corrigieron cuatro
problemas y se agregó una referencia, así que las cifras finales son posteriores a
mirar los datos.

- **Regularización por eje.** Antes era una sola para todos los ejes y K=2 no podía
  apagar el segundo. Daba una pérdida artificial de 0,013 en el ECM.
- **Orden inicial de los ejes.** Podían empezar invertidos. Lo detectó una prueba.
- **Reajuste de los ejes previos** al sumar uno nuevo.
- **Simulación.** El primer eje simulado era demasiado débil. Ahora tiene dos bandos,
  el segundo es un gradiente y la calibración se detiene si no cubre lo observado.
- **Referencia de un solo eje (nueva).** 100 simulaciones sin segundo eje, para
  juzgar las mejoras por tema de la parte 2.

## Resultado

**No aparece un segundo eje como el del artículo. No se descarta uno débil.**

| Parte 1 · ECM en votos reservados | ECM | Mejora | IC 95 % por notas | IC 95 % por personas |
|---|---:|---:|---:|---:|
| De 0 a 1 eje | 0,0833 | 0,0778 | 0,0723 a 0,0832 | 0,0691 a 0,0874 |
| De 1 a 2 ejes | 0,0831 | 0,0002 | −0,0002 a 0,0006 | −0,0000 a 0,0005 |
| De 2 a 3 ejes | 0,0829 | 0,0001 | −0,0002 a 0,0005 | −0,0001 a 0,0004 |

El segundo eje baja el ECM un 0,3 %, y a lo más un 0,8 % según el intervalo. En
el artículo baja un 12 % (RMSE de 0,3085 a 0,2899). Ambos intervalos de la
parte 1 incluyen cero. La regla conjunta de las partes 1 y 2 queda sin respaldo.

| Parte 2 · tema reservado | Notas | Votos | ECM con un eje | Mejora con dos | p Holm, permutación | p Holm, referencia de un eje |
|---|---:|---:|---:|---:|---:|---:|
| Pandemia | 206 | 1.295 | 0,0814 | 0,0001 | 0,015 | 0,95 |
| Elecciones | 105 | 772 | 0,0707 | −0,0005 | 1 | 1 |
| Policía | 68 | 538 | 0,0953 | 0,0021 | 0,015 | 0,28 |
| Migración | 18 | 125 | 0,0697 | −0,0002 | 1 | 1 |
| Armas | 27 | 192 | 0,1056 | 0,0055 | 0,015 | 0,0495 |

Tres temas pasan la regla de permutación de la parte 2. En simulaciones con un
solo eje verdadero, **6 de 30** también superan el mínimo de dos temas de esta
parte. La permutación puede detectar correcciones menores del primer eje.
Frente a la referencia añadida tras observar los datos solo queda armas, con
27 notas y un p ajustado en el mínimo que permiten 100 simulaciones. Es una
pista exploratoria. En pandemia la mejora es del 0,15 % del ECM. En el artículo,
el segundo eje baja el de COVID cerca de un 35 %.

**Parte 3.** En 365 notas, el acierto por parejas pasa de 77,4 % con un eje a
76,8 % con dos (−0,6 puntos, IC 95 % de −1,4 a 0,1). Sumar un eje no mejora
nuestro pronóstico.

## Alcance de la calibración

La [tabla de potencia](birdwatch-axes-power.csv) conserva la frecuencia de
éxito de cada parte por separado. A razón 0,86 las dos partes pasan en las
mismas 20 de 20 simulaciones. A razón 0,5 pasan 6 de 20 en la primera y 12 de
20 en la segunda. Entre cero y seis pudieron pasar ambas. Para medir la
frecuencia de aciertos y falsos positivos de la regla conjunta en todos los
escenarios falta guardar la intersección por réplica.

En la parte 2, el [código](../../scripts/birdwatch_axes.py) usa 20 divisiones
por mitades y 999 permutaciones en los datos observados. Para simular la
decisión usa cinco divisiones y hasta 199 permutaciones, con parada anticipada.
Las 100 simulaciones de referencia usan cinco divisiones. Estos resultados
orientan sobre la sensibilidad del método. Antes de usar la regla en una
confirmación conviene igualar los presupuestos y repetir la calibración.

## Qué significa para el clivaje

- En esta muestra, usar un solo eje para pronosticar coincidencias es razonable.
- Un segundo eje no parece explicar por qué [ningún par de temas](joint.md) pasó la
  prueba conjunta. La falta de votos por tema sigue siendo una explicación posible.
- No contradice al artículo. Aquí hay 550 personas del piloto de 2021 y se mide
  `agree`. Allí hay un millón en 2026 y se mide utilidad. El segundo eje pudo
  aparecer después, o depender de la población o de la pregunta.
- La permutación del artículo se parece a la nuestra. Conviene probarla con datos
  de un solo eje antes de adoptarla. Esto no muestra que su resultado falle, porque
  su mejora es mucho mayor.

## Reproducción

```bash
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_axes observed
OPENBLAS_NUM_THREADS=1 python -m scripts.birdwatch_axes power
python -m scripts.birdwatch_axes compare
```

`observed` y `power` son independientes. En paralelo tardaron 90 segundos en 12
núcleos. Salidas: [ejes](birdwatch-axes-rank.csv), [temas](birdwatch-axes-topics.csv),
[potencia](birdwatch-axes-power.csv), [referencia](birdwatch-axes-reference.csv).

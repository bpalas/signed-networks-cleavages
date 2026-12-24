# ¿Cuánto del eje anterior sigue prediciendo relaciones nuevas?

**Resultado exploratorio.** En Chile los bandos anteriores predicen relaciones
entre actores conocidos incluso cuando la pareja estaba ausente del entrenamiento
anterior. Actualizar el eje mejora el acierto en el panel común. Ambas cosas
pueden coexistir. El contraste mide transferencia predictiva de una bipartición
y deja abiertas las demás condiciones de [DF4](../df4.md).

## Definición

En dos ventanas 0 y 1 estimamos por separado los bandos binarios $z_0,z_1$
mediante el signo del vector propio principal de la adyacencia regularizada
por grado. Cada tema reservado $k$ queda fuera del ajuste. En la intersección
de actores con pronóstico definimos

$$B_{st}^k = \tfrac12 \sum_{r\in\{-1,1\}}
 P(z_{si}z_{sj}=r\mid Y_{ijt}^k=r).$$

Usamos frecuencias empíricas. Si falta un signo, el acierto balanceado queda
indefinido. Para cada columna t, los dos predictores ven exactamente las
mismas parejas. La comparación inversa sirve solo como diagnóstico retrospectivo.

- **Estructura transferible entre capas**. Observar $B_{00}$ y $B_{11}$ por
  separado. Exigir señal en ambos extremos antes de interpretar un realineamiento.
- **Continuidad de integrantes**. $A=(1+|z_0^T z_1|/n)/2$ en n actores comunes.
  Cambiar el nombre de los bandos deja A y B invariantes. Bandos muy desiguales
  pueden inflar A.
- **Ventaja de actualizar**. $G=(B_{00}-B_{10}+B_{11}-B_{01})/2$.
  Es la pérdida media al intercambiar ejes. Si los bandos coinciden salvo
  orientación, G es cero. El recíproco falla cuando las capas pierden señal.

La hipótesis de realineamiento predice estructura en ambos extremos, descenso
de A y ventaja local en ambas direcciones. Para distinguir cambio de error de
estimación la [calibración B3](b3-stable.md) estudia G con bandos fijos, cobertura y ruido variables. Falta ajustar el control a la estructura de artículos y actores de Chile.
Los p0 y p1 del [panel](axis-empirical.csv) comparan cada acierto local con 199
permutaciones simples de etiquetas. Son diagnósticos descriptivos sin ajuste
por multiplicidad. Ninguno prueba un cambio temporal.

## Ensayo con verdad conocida

[300 simulaciones](axis-synthetic.csv), 50 semillas emparejadas entre seis
escenarios, 160 actores, dos ventanas, tres capas con 1.200 parejas disjuntas
por capa dentro de cada ventana y 15 % de errores independientes de signo
(50 % en ruido). Ajustamos con A y reservamos B y C. Los dos ejes plantados
son ortogonales y balanceados. Medias en porcentaje, G en puntos.

| Escenario | Capa | Local inicial | Local final | Acuerdo | G |
|---|---|---:|---:|---:|---:|
| Estable | B | 84.5 | 84.8 | 99.6 | 0.0 |
| Ruido | B | 50.0 | 50.1 | 52.7 | 0.1 |
| Emergencia | B | 50.0 | 84.8 | 53.0 | 17.5 |
| Desaparición | B | 84.5 | 50.1 | 53.4 | 17.1 |
| Realineamiento conjunto | B | 84.5 | 84.8 | 50.3 | 34.6 |
| Fragmentación temática | B | 84.5 | 84.8 | 99.6 | 0.0 |
| Fragmentación temática | C | 84.7 | 49.8 | 99.6 | 0.0 |

Cuando solo C cambia de eje, la partición de A sigue prediciendo B y deja
de predecir C. Distinguir esa divergencia de una pérdida de señal propia de C
requiere validar C internamente. G por sí solo también confunde emergencia
y desaparición.

## Chile RED-V5

Usamos la [selección por titulares y agregación previas](chile-v5.md).
Los períodos se identifican por su año inicial y duran cuatro años.
En los paneles comunes (315 y 370 actores) el acuerdo es 83.5 % y 83.0 %.
En las cuatro celdas tema × transición, actualizar mejora el acierto futuro
entre 6.0 y 7.1 puntos sobre el mismo conjunto de parejas.

### Pronóstico sin exigir que el actor siga activo en entrenamiento futuro

Congelamos el eje anterior y separamos parejas según su presencia en el
entrenamiento anterior antes de agregar signos, incluso si acabaron en empate.
Una pareja ausente pudo aparecer en artículos reservados o en otras épocas.
La referencia pronostica positivo si el promedio de las fracciones positivas
previas de ambos actores supera 0.5. Un empate aporta medio acierto.
[Resultados completos](axis-pairs.csv), incluidos los pares repetidos.

| Bloque de prueba | Tema | Parejas ausentes evaluables / total | Eje anterior | Frecuencia |
|---|---|---:|---:|---:|
| 2018–2021 | Previsión | 670 / 1181 | 63.2 % | 57.7 % |
| 2018–2021 | Seguridad | 326 / 501 | 73.0 % | 50.8 % |
| 2022–2025 | Previsión | 517 / 771 | 65.0 % | 55.6 % |
| 2022–2025 | Seguridad | 425 / 641 | 74.1 % | 50.1 % |

En 1.999 permutaciones de bandos dentro de los estratos previos de grado
y fracción positiva definidos en chile_v5.fit, ninguna iguala el acierto
observado en cada una de las ocho comparaciones (Holm p = 0.004 en las ocho).
El contraste se añadió tras ver los aciertos. Evalúa intercambiabilidad
dentro de estratos. La diferencia frente a frecuencia es descriptiva.
La selección de prensa, la extracción automática, la cobertura parcial y
la dependencia entre artículos limitan la interpretación.

## Alcance entre dominios

- [Birdwatch](fraxanet.md), reconstrucción independiente del primer y segundo
  trimestre de 2021. Las figuras disponibles de Fraxanet carecen de trayectorias
  individuales. Excluimos tuits que cruzan trimestres o clases y reservamos
  error factual. Con al menos cinco evaluaciones de entrenamiento, quedan
  77 actores comunes de 195 y 299. Usamos productos de votos sumados por
  pareja y el signo de la suma en prueba, excluyendo empates. Sobre 193
  parejas del segundo trimestre el eje previo alcanza 90.0 % y el actual
  87.3 %. La escasa intersección limita la extrapolación.
- [FF49](persistence.md), quinquenios 1995–2019. Entrenamos con correlaciones
  de carteras ponderadas por valor en meses pares y evaluamos equiponderadas
  en meses impares. En bruto hasta faltan pares negativos. Al retirar el
  primer componente en cada muestra, el mayor G aparece entre 2000–2004
  y 2005–2009 (17.6 puntos, acuerdo 67.3 %). Al invertir meses se mantiene
  (16.6 puntos, acuerdo 65.3 %). Las dos vistas comparten activos. Esta
  sensibilidad al procesamiento impide afirmar un clivaje financiero general.

## Reproducción

Desde la raíz, con el entorno Python instalado y las fuentes de los estudios
enlazados disponibles localmente. Chile requiere acceso al corpus privado.
Solo se exportan agregados.

```bash
for mode in synthetic empirical pairs; do
  python -m scripts.axis_continuity "$mode" > "results/axis-$mode.csv"
done
python -m pytest tests/test_axis_continuity.py
```

Siguiente prueba. Dividir los artículos de cada ventana por fuente y fecha,
reestimar dos ejes independientes por ventana y comparar la pérdida entre
ventanas con la pérdida dentro de cada ventana, igualando cobertura. Repetir
en temas revisados antes de atribuir la diferencia a cambios políticos.

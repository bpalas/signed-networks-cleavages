# B2 · Hipótesis y criterios de evidencia para Chile v5

**Propuesta v1 para revisión antes de evaluar signos nuevos.** La
[configuración](../../configs/experiments/chile_b2_v1.yaml) fija cinco
contrastes principales para un solo par de temas. Los umbrales son decisiones
de diseño pendientes de calibración. Este protocolo desarrolla la
[PR 2](https://github.com/bpalas/signed-networks-cleavages/blob/bdc02d048b311627e76b262d5fe29ff0e72cf4c0/docs/spec.md)
y la [contribución B1](contribution.md). No constituye un registro independiente
de los resultados del [piloto](chile-v5.md).

## Qué se pone a prueba

| Contraste | Ajuste de un solo eje | Destino y afirmación permitida |
|---|---|---|
| C1, tres pruebas | En cada cuatrienio, usar los demás temas y excluir todo artículo de a o b. | Predecir ambos temas en el mismo período. El respaldo se limita al par y ventana estudiados. |
| C2, dos pruebas | Congelar el eje de C1 del período anterior, sus actores y sus estratos. | Predecir ambos temas del período siguiente entre actores conocidos cuyas parejas faltaban en el entrenamiento previo. Mide transferencia temporal. |

Los bloques son 2014–2017, 2018–2021 y 2022–2025. Usar solo transiciones
adyacentes. Excluir 2026 parcial. Para cada prueba y tema j, definir

- BA = (sensibilidad al signo positivo + sensibilidad al negativo) / 2.
- Δⱼ = 100 × (BA observada − media de BA bajo el nulo), en puntos porcentuales.
- Efecto conjunto D = mínimo de Δₐ y Δᵦ. Reportar siempre ambas componentes.

**Hipótesis nula conjunta.** En al menos un destino, los bandos son
intercambiables bajo el control estratificado definido abajo. La alternativa
es que ambos destinos tengan una ventaja positiva frente a ese control. Para
C2 la partición procede del pasado. El estadístico usa el producto de los
bandos, invariante a invertir simultáneamente sus etiquetas.

## Qué congelar antes de abrir la evaluación

1. A8 registra versión de temas, corpus, huellas de artículos, asignador y
   reglas de exclusión. Entre pares validados, maximizar el mínimo número de
   actores compartidos por bloque según cobertura sin signos. Desempatar por
   identificadores ordenados. Exigir al menos una capa de entrenamiento.
   Si falta un par admisible, conservar las cinco filas indeterminadas.
   No reemplazar el par tras ver resultados.
2. Con un asignador o una selección que haya usado años futuros, declarar
   toda la serie retrospectiva. Para una réplica prospectiva, fijar el par y
   el asignador con datos anteriores al primer destino, usando solo cobertura
   histórica en la regla anterior. Reservar nuevos períodos en otro registro.
3. Separar por artículo antes de agregar. Un artículo con ambos temas puede
   aportar a ambos destinos y queda entero fuera del ajuste. Verificar
   intersección vacía de identificadores. Colapsar duplicados de la misma
   arista en varias capas de entrenamiento. Por pareja sin orden tomar
   mayoría dentro de artículo y luego entre artículos, descartando empates
   en cada paso. Una pareja vale un voto por destino y bloque.
4. Aplicar el [estimador espectral del piloto](../../scripts/chile_v5.py)
   a la red de entrenamiento agregada como una sola capa. Grado mínimo cinco
   antes de inducir el subgrafo. Excluir bandos cero. Prohibir ajustes con
   los signos reservados. En C2 identificar parejas previas en los registros
   del entrenamiento anterior antes de resolver empates. Una pareja ausente
   allí pudo aparecer en otra fuente o en otro período.
5. En cada destino contar las parejas disponibles tras la agregación y,
   para C2, tras excluir las vistas. Formar el panel común con actores que
   tienen bando y aparecen en ambos destinos elegibles. Puntuar solo parejas
   con ambos extremos en el panel. La cobertura es la fracción puntuada del
   total disponible por destino. Publicar ambos denominadores, actores,
   artículos, parejas, signos y exclusiones. Las parejas pueden diferir
   entre temas.

## Nulo y decisión

Condicionar en los signos y oportunidades observadas del destino. Permutar
los bandos del panel dentro de estratos del entrenamiento por grado
(5–9, 10–19, 20–39, 40 o más) y fracción positiva (cinco intervalos de ancho
0,2, cerrados a izquierda e incluyendo 1 en el último). Mantener tamaños
por bando en cada estrato. Usar la misma permutación para ambos temas,
9.999 réplicas y generadores derivados de la semilla 271828 por índice de
contraste en el YAML. La intercambiabilidad dentro de estratos es un supuesto.
El control no reproduce toda la dependencia de red. B4 contrastará márgenes
fijos y sensibilidad al historial.

Por tema usar p unilateral = (1 + número de BA permutadas ≥ observada) /
10.000. Usar p conjunta = máximo de las dos p, como en la
[prueba conjunta](joint.md). Aplicar Holm a las cinco p conjuntas en una
sola familia a nivel 0,05. Conservar p = 1 para toda fila indeterminada.
Esta corrección admite dependencia entre ventanas. No incorporar nuevos
pares, modelos o períodos a esa familia después de inspeccionar resultados.

| Estado en el [código](../../python/signed_roles/b2.py) | Regla y lectura |
|---|---|
| `indeterminado` | Falta la prueba, falla la calibración, el límite inferior de potencia conjunta es menor que 80 %, o algún tema tiene cobertura menor que 50 %, menos de 30 parejas de algún signo o nulo constante. |
| `respaldo` | Se superan los filtros, D > 0 y p conjunta ajustada ≤ 0,05. Separar la significación de la magnitud observada. |
| `sin_respaldo` | Prueba evaluable que no cumple la regla anterior. Sigue siendo posible un efecto pequeño. La ausencia de significación no prueba equivalencia. |

El 50 % restringe inferencias a ventanas con al menos la mitad de parejas
cubiertas. Con 30 por signo un error individual pesa a lo sumo 1,67 puntos
de BA. Son mínimos operativos. Para cada tema informar además intervalos
descriptivos del 95 % por percentiles en 2.000 remuestreos de artículos
por bloque, compartiendo multiplicidades entre temas y repitiendo ajuste y
agregación. Registrar réplicas inválidas y omitir el intervalo si superan
el 5 %. Estos intervalos no resuelven dependencia residual entre actores.

## Potencia y ejemplo reproducible

La alternativa de planificación es una mejora de **5 puntos por tema**,
equivalente a pasar de 50 a 55 % con referencia equilibrada. Es una escala
de sensibilidad propuesta, no el umbral de rechazo. Bajo igual número de
parejas de cada signo, aciertos independientes y probabilidad común de
acierto, BA coincide con la proporción de aciertos. Calcular la cola binomial
exacta con referencia 0,5 al primer corte Holm (0,01) y elevar la potencia
individual al cuadrado para dos temas independientes.

| Parejas por tema | Potencia conjunta a +3 puntos | +5 puntos | +7 puntos |
|---:|---:|---:|---:|
| 500 | 2,3 % | 20,0 % | 60,7 % |
| 1.000 | 10,1 % | 61,9 % | 96,2 % |
| 1.500 | 24,0 % | 87,8 % | 99,8 % |

[Tabla completa](b2-power.csv). El ejemplo ilustra el coste de exigir dos
éxitos. No usar esos tamaños ni esas potencias para clasificar Chile.

**Calibración previa en B3–B5.** Simular por diseño 2.000 réplicas por
escenario con oportunidades, recurrencia, actores compartidos y artículos
agrupados como en el panel. Reajustar el eje en cada réplica y reproducir la
familia completa. Incluir nulo global, nulo parcial con señal solo en un tema,
bandos persistentes y rotación. Calibrar la intensidad en una simulación
separada hasta lograr +5 puntos esperados por destino, con alternativas de
+3 y +7 para sensibilidad. Usar semillas independientes para evaluación.
Estimar potencia por contraste a +5 con las otras filas bajo el nulo y contar
fallos de cobertura como fracasos. Evaluar el rechazo antes de aplicar el
filtro de potencia para evitar circularidad.

Usar el extremo inferior de Wilson bilateral al 95 % para la potencia
(`power_lower`). Exigir que el extremo superior de Wilson del error familiar
bajo cada escenario nulo sea ≤ 0,065, tolerancia Monte Carlo propuesta
alrededor de 0,05. Solo marcar `calibrated=True` si se verificaron el diseño,
la ausencia de filtraciones y esos controles. Si falla, revisar el protocolo
en otra versión antes de evaluar. No recalibrar mirando el destino real.

## Qué queda separado del contraste principal

- **T[i,j]** aprende solo en i y prueba en j. **A[j]** usa todas las capas
  salvo j. Igualar presupuesto y excluir artículos compartidos. Son
  diagnósticos exploratorios. Una columna favorable puede mezclar ejes
  distintos. Dejar los roles de organizador o transversal pendientes de
  calibración específica.
- **Persistencia.** Exigir respaldo de C1 en origen y destino y de C2 en la
  transición para hablar de continuidad predictiva del eje común. Comparar
  además parejas repetidas, frecuencia individual e historial del tema en
  unidades idénticas. Superar el nulo no implica superar el historial.
  Una caída de C2 con C1 vigente motiva estudiar rotación. Para atribuir
  cambio se necesita un contraste directo con error de estimación y recambio
  controlados. Una diferencia entre significaciones no basta.
- **DF4.** C1 y C2 son preguntas. El antagonismo Cl1 exige su propio nulo de
  permutación de signos. La transferencia informa alineación Cl2 y la
  continuidad aporta evidencia sobre Cl3. El anclaje Cl4 exige etiquetas
  externas. Ninguna fila por sí sola demuestra el clivaje completo.

Desde la raíz del repositorio se pueden reproducir el ejemplo y las pruebas.

```bash
.venv/bin/python -m scripts.b2_power
.venv/bin/python -m pytest tests/test_b2.py tests/test_b2_power.py
```

La función `decide` recibe estadísticas agregadas de dos temas por contraste.
El cálculo de las permutaciones, remuestreo y calibración empírica queda en
los experimentos posteriores. Esta versión no lee datos privados.

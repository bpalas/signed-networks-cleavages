# 01c · Protocolo

Escrito el 24 de diciembre de 2026, **antes de calcular ningún pronóstico** de este
experimento. Antes solo se examinaron esquema, calidad y tamaños (votos, votantes,
comentarios). Se conocían ya [01b](../01-precision.md) y la
[transferencia contemporánea en DerStandard](../../derstandard-pilot.md), que mostró
bandos informativos en 2019. Cualquier cambio posterior se anota al final con su motivo.

## Pregunta

¿Una división política aprendida en el pasado anticipa acuerdos y conflictos futuros
entre actores sin interacción previa observada?

## Hipótesis

- **H1.** El eje predice mejor que las tendencias individuales en parejas inéditas.
- **H2.** El eje aporta por encima de vecinos comunes (híbrido frente a vecinos).
- **H3.** La ventaja se repite en trimestres distintos.
- **H4.** Una partición de unos temas anticipa signos en un tema reservado, más entre
  temas políticos que hacia deporte.

## Relaciones (no se mezclan)

1. **Coincidencia entre evaluadores** (principal). Dos personas que votan el mismo
   comentario coinciden (+1) o discrepan (−1). El signo de la pareja en un bloque es la
   mayoría. Los empates quedan fuera del objetivo y cuentan como antecedente.
2. **Voto dirigido a autor** (adicional). El signo es la mayoría de los votos de una
   persona a los comentarios de un autor. Antecedente es un voto previo en esa dirección.

## Tiempo

- Los votos no tienen fecha. Heredan la de su comentario (`Timestamp`, hora de Viena),
  que es una cota inferior de la fecha del voto. Se evalúan **cohortes de comentarios**.
  Un comentario del pasado pudo recibir votos durante el bloque de prueba.
- Piloto: entrenar en 2019T1, validar en 2019T2. Congelar las decisiones, volver a
  estimar con 2019T2 y probar en 2019T3.
- Objetivo: solo comentarios de artículos sin ningún comentario anterior al bloque,
  lo que también separa hilos.
- Inédita: ninguna coincidencia en comentarios anteriores al bloque desde 2013, en
  cualquier tema, incluidos empates.
- Panel: votantes (o autores, en la relación dirigida) con al menos 5 votos en el
  bloque de entrenamiento.

## Modelos

| | Modelo | Puntaje de la pareja |
|---|---|---|
| A | Mayoría | signo más frecuente del entrenamiento |
| B | Tendencias | producto de los votos medios, con 5 votos de saldo cero |
| C | Eje original (01b) | vector propio de la matriz centrada por comentario, normalizada por grado más el grado medio |
| D | Eje regularizado | como C con desplazamiento τ × grado medio, τ ∈ {0, 0,25, 4, 16}, o sin normalizar |
| E | Vecinos comunes | suma de productos de signos / (vecinos + k) |
| F | Híbrido 01b | media de (eje C × respaldo de ambos) y E |
| G | Comunidades con neutrales | PCD con β ∈ {0,1, 0,35}; sin bando no se pronostica |
| H* | Frustración | reconstrucción del algoritmo descrito por Fraxanet y colaboradores |

**H\*** no es el método original: no hay código público verificable. Minimiza la
frustración con dos grupos por reubicación y varios reinicios sobre el mismo grafo de
entrenamiento. No aplica su filtro de aristas (varianza Beta < 10⁻⁴), que exige miles
de observaciones por pareja.

## Selección, solo en validación

Maximizar `min(precisión acuerdo, precisión conflicto)` con sensibilidad ≥ 40 % en
cada signo y acierto balanceado no más de 2 puntos por debajo de C (umbral natural).
Umbrales de −1 a 1 cada 0,01. τ, β y k ∈ {1, 5, 20} se eligen igual. Si nada es
admisible se conserva el umbral cero. Desempates: acierto balanceado y umbral más
cercano a cero. Se publica siempre también el umbral cero.

## Comparación y cobertura

- La tabla principal usa **las mismas parejas**: ambos actores con bando en C.
  G se muestra además con su cobertura propia; en la tabla común sus neutrales se
  pronostican como la clase mayoritaria.
- Cobertura = parejas puntuadas / parejas inéditas con signo del bloque, incluidas las
  de actores fuera del panel.
- Curvas de abstención: retirar las parejas con menor distancia al umbral o menor
  |x_i x_j| (confianza en el bando). No sustituyen a la comparación sin abstención.

## Incertidumbre

Intervalos del 95 % con 500 réplicas sobre una muestra uniforme de parejas, con pesos
exponenciales por actor (producto en la pareja) y por artículo (se recalcula el signo
de la pareja). Los artículos contienen sus comentarios e hilos. No incluyen la
incertidumbre de estimar los modelos.

## Criterios de decisión

Un resultado es **especialmente interesante** si en prueba la configuración elegida:

1. supera 70 % de precisión en ambos signos;
2. mejora la menor precisión en ≥ 3 puntos frente a B y a E, con intervalo sin cero;
3. se repite en ≥ 75 % de las ventanas móviles.

**El eje se atribuye una mejora** solo si F supera a E o C supera a B en la menor
precisión (≥ 3 puntos, intervalo sin cero). En otro caso se informa como negativo.

## Ventanas móviles

Para cada trimestre objetivo *t*: entrenar en *t−1* y probar en *t*, con umbrales
elegidos en la ventana anterior (entrenar *t−2*, validar *t−1*). De 2013T3 a 2022T1.
**2022T2–T4 no se abre**: está reservado para la
[confirmación de persistencia](../../derstandard-history.md) aún pendiente.
Las ventanas comparten actores y no son réplicas independientes.

## Transferencia temática

Temas `inland`, `international`, `panorama`, `wirtschaft`, `sport`, `web`. Eje
estimado en el bloque anterior con un tema de origen, con los otros cinco (dejar uno
fuera) o con todos; objetivo en otro bloque y un solo tema. Umbrales fijos en cero y
elegidos en 2019T2. El antecedente sigue incluyendo todos los temas. `inland` e
`international` son política; `sport` y `web` el contraste menos político.

## Alcance

Capacidad predictiva, no causalidad. Coincidir en un voto no es interactuar. Las
cuentas borradas aparecen sin identificador y se excluyen.

# ¿Cuánto consenso puede inducir la supra-Laplaciana?

Este control responde a [M2](questions.md). El acoplamiento penaliza las
diferencias entre copias de cada actor. Una alta alineación después del ajuste
puede aparecer incluso cuando todos los signos son aleatorios.

## Resultados

Promedios de 100 paneles por escenario. Las flechas comparan ejes independientes
con el ajuste conjunto de peso 1 en cada dimensión.

| Escenario | Recuperación de bandos | Alineación temática | Persistencia |
|---|---:|---:|---:|
| Eje común estable | 0,830 → 1,000 | 0,504 → 0,997 | 0,504 → 0,996 |
| Temas ortogonales estables | 0,830 → 0,383 | 0,017 → 0,993 | 0,504 → 0,995 |
| Cambio conjunto a un eje ortogonal | 0,830 → 0,542 | 0,504 → 0,996 | 0,016 → 0,984 |
| Signos al azar | 0,137 → 0,134 | 0,031 → 0,996 | 0,034 → 0,994 |

Cuando los temas se cruzan, conectar solo períodos recupera 0,973. Cuando
los bandos cambian simultáneamente, conectar solo temas recupera 0,993.
Elegir una estrategia sabiendo el escenario es una ventaja artificial.
Los pesos aquí son controles fijos. Falta seleccionarlos sin ver la verdad.

El [CSV](supra-controls.csv) contiene las cinco configuraciones, los cambios
frente a la estimación independiente y los errores estándar de diferencias
pareadas. Con signos al azar, la diferencia en recuperación es −0,0033
(error estándar 0,0099) y la diferencia en alineación es +0,9648 (0,0017).

## Diseño

- Cada panel tiene tres temas, dos períodos y 32 actores presentes en todas
  las redes. Las particiones se construyen permutando conjuntamente tres
  columnas binarias balanceadas y ortogonales. Cada red es completa.
  El signo del producto de los bandos se invierte independientemente con
  probabilidad 0,35. En el control con probabilidad 0,50 las etiquetas de
  referencia son independientes de los signos. El solapamiento absoluto
  tiene valor positivo incluso por azar.
- Usamos la [Laplaciana normalizada con signo](../supra.md) por bloque.
  La matriz de grafos tiene temas en filas y períodos en columnas.
  Se conectan copias de igual identificador dentro de un tema entre períodos
  adyacentes y dentro de un período entre todos los pares de temas.
  Cada enlace añade al objetivo el peso por la diferencia de coordenadas
  al cuadrado. Los pesos (tiempo, tema) son (0,0), (1,0), (0,1), (0.1,0.1)
  y (1,1). Resolvemos cada grupo de bloques desacoplado por separado.
- La recuperación es la media del solapamiento absoluto entre signos estimados
  y bandos de referencia por bloque. La alineación es la correlación cuadrática
  media entre ejes de temas dentro de cada período. La persistencia es la
  correlación cuadrática media entre períodos dentro de cada tema. Ambas
  usan coordenadas continuas y son invariantes a la orientación global.

Este control usa redes densas y dos períodos para aislar el efecto de acoplar.
Difiere del [experimento de agregación](recovery.md) en población, densidad
y objetivo. Sus números no permiten ordenar los métodos entre estudios.

## Reproducción

Con el entorno Julia del proyecto instalado, ejecutar desde la raíz

```bash
OPENBLAS_NUM_THREADS=1 julia --project=julia/SignedRoles julia/supra_controls.jl 100 > docs/research/supra-controls.csv
```

[Operador](../../julia/SignedRoles/src/supra.jl) · [Simulación](../../julia/supra_controls.jl) · [Pruebas](../../julia/SignedRoles/test/supra.jl)

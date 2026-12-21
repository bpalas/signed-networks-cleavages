# Plan de migración a Rust

**Estado · propuesta.** La [spec del motor](spec.md) define el resultado a
preservar. Este plan permite avanzar con el artículo mientras se valida Rust
en una rama independiente. Cada fase deja una entrega revisable y una decisión
explícita de continuar, corregir o detener la migración.

## Qué sabemos del benchmark

Tomamos como punto de partida [signed-kernels-bench en 38263b6](https://github.com/bpalas/signed-kernels-bench/tree/38263b6830ae1f83efae2a569392051dce519807).
En esa revisión no se versionaron `results/full/runs.csv` ni el informe
completo. La elección de Rust es una hipótesis de ingeniería pendiente de
medición. El modo de CI comprueba ejecución y paridad en pequeño.

El [prototipo Rust](https://github.com/bpalas/signed-kernels-bench/blob/38263b6830ae1f83efae2a569392051dce519807/rust/src/main.rs)
ya implementa permutación, un par propio, búsqueda local y una réplica
de Cl1. Se pueden adaptar sus módulos de grafo, álgebra y PCD conservando
origen, revisión y licencia. Hay tres diferencias con producción.

- El prototipo lee grafos TSV y resume `pol_e`. El artículo requiere Arrow,
  cuatro estadísticos, el panel de actores y la partición que consume Cl4.
- El benchmark deriva los reinicios desde cada réplica. La referencia DF4
  fija la semilla de PCD. La prueba controlada debe incluir los órdenes de visita
  y las asignaciones iniciales para detectar desviaciones.
- El benchmark aísla un par propio y mide núcleos. La ejecución completa
  incluye carga, construcción del grafo, parada secuencial y escritura.

## Entregas propuestas

| PR | Trabajo | Condición para cerrar |
|---|---|---|
| R0 · Referencia | Generar casos sintéticos mínimos desde Julia, conservar entradas, resultados sin redondear, particiones y trazas aleatorias. Fijar revisiones y entorno. | Una segunda ejecución de Julia reproduce los casos. La batería falla al alterar un signo, un neutral o una parada. |
| R1 · Lectura | Crear `rust/`, CI de Cargo y lector Arrow con grafo disperso y mapa de activos. | Coinciden nodos, períodos y aristas con Julia. Las entradas inválidas producen errores. |
| R2 · Detector | Portar por separado permutación, autovector y PCD. Añadir repetición controlada de las trazas de R0. | Se cumplen las tolerancias de la spec en cada núcleo y en la partición observada. |
| R3 · Cl1 | Añadir réplicas paralelas, parada, estadísticos y ejecutable independiente. | Coinciden los cuatro estadísticos con trazas compartidas. Pasan casos límite y reproducibilidad por número de hilos. |
| R4 · Comparación | Ejecutar ambos motores en directorios distintos, medir coste completo e ensayar el flujo híbrido con Cl4 en un YAML de validación. | Hay un informe de paridad, rendimiento y discrepancias. Los resultados oficiales siguen saliendo de Julia. |
| R5 · Adopción opcional | Incorporar un selector explícito de motor al flujo DF4 y alimentar Cl4 con los lados de Rust. | Un experimento completo pasa los controles de adopción y se ha ensayado la vuelta a Julia. |

R0 puede comenzar junto con el benchmark. Reservar el trabajo de integración
R4–R5 hasta contar con evidencia de rendimiento y paridad. Cada PR debe
poder retirarse sin invalidar las ejecuciones anteriores.

## Dos decisiones distintas

### A. ¿Conviene continuar con Rust?

En una máquina fija, preparar los datos y compilar las implementaciones según
el [README del benchmark](https://github.com/bpalas/signed-kernels-bench/blob/38263b6830ae1f83efae2a569392051dce519807/README.md).
Desde ese repositorio, con `SIGNED_DATA` apuntando a las redes procesadas,
ejecutar los comandos existentes.

```bash
python -m pytest tests/test_parity.py
python bench.py --mode full
python report.py results/full
```

Guardar `runs.csv`, `report.md`, revisión de ambos repositorios, CPU, RAM,
sistema, compiladores, opciones de compilación e hilos. Revisar exclusiones
por tamaño, errores, tiempos agotados y cobertura de redes y semillas. No
mezclar commits ni extrapolar una medición de 300.000 a un millón de aristas.

Seguir la [regla implementada](https://github.com/bpalas/signed-kernels-bench/blob/38263b6830ae1f83efae2a569392051dce519807/python/skb/report.py)
para `cl1_replicate` con 12 hilos en **ambos** tamaños. Por red y semilla
se compara la mediana de tiempos con la de Julia. Por tamaño se resume
mediante la media geométrica de esas razones en puntos comparables.
C++ tiene prioridad si cada alternativa tarda más de 1,5 veces su tiempo
en ambos tamaños. En otro caso Rust califica si Rust/Julia ≤ 1,5 en ambos.
Exigir paridad y cobertura de las implementaciones antes de decidir. Con
evidencia incompleta mantener Julia y documentar qué medición falta.
Una razón de 1,5 admite que Rust tarde un 50 % más.

### B. ¿Conviene usar Rust en el artículo?

Propuesta de evaluación para acordar y versionar **antes** de medir R4.

1. Usar los controles plantados estático y temporal y el Senado de
   [df4.yaml](../../configs/experiments/df4.yaml). Añadir una red grande
   reproducible si esos casos no representan la carga prevista. Registrar
   hashes y mantener los datos privados fuera de Git.
2. Separar la prueba con trazas idénticas de la comparación con azar propio.
   Para esta última fijar antes del análisis un margen por estadístico en
   sus unidades naturales, el número de semillas y la potencia, usando
   repeticiones Julia contra Julia en datos de calibración separados.
   Exigir que los intervalos de equivalencia queden dentro de los márgenes
   en datos reservados. Si la precisión es insuficiente, ampliar réplicas
   o mantener el motor de referencia. Comparar por separado la distribución
   del número de réplicas y las decisiones con parada secuencial.
3. Medir tiempo de pared y memoria máxima de procesos hijos incluidos.
   Alternar el orden de los motores, fijar el mismo presupuesto de CPU y
   usar BLAS con un hilo. Separar el arranque en frío del tiempo en caliente.
   Publicar mediana y rango intercuartílico de al menos cinco pares de
   ejecuciones por configuración. Informar Cl1 aislado y DF4 completo.
4. Para cambiar el valor predeterminado, exigir paridad, ausencia de cambios
   sin explicar en los veredictos y mejora reproducible del tiempo de DF4
   completo dentro de la memoria disponible. Si solo mejora un núcleo,
   conservar la ejecución opcional. Registrar la decisión en este plan.

## Integración, CI y vuelta atrás

- Mantener los YAML existentes con Julia como valor por defecto. En R4
  añadir una configuración de comparación independiente. En R5 proponer
  `cl1_backend: rust` como opción explícita del paso DF4. El orquestador
  debe asignar un presupuesto de hilos por paso paralelo.
- Al activar Rust, omitir el cálculo Julia de Cl1, verificar cobertura y
  correspondencia de los lados por red, período y nodo, y pasarlos al cálculo
  de Cl4. Mantener Cl2 y Cl3 en Julia. Reunir las cuatro cláusulas una sola
  vez antes de [aplicar las correcciones](../../scripts/df4.py). Comprobar
  claves duplicadas y filas ausentes contra la ejecución de referencia.
- Ampliar la [CI actual](../../.github/workflows/ci.yml) desde R1 con
  `cargo fmt --check`, `cargo clippy --locked --all-targets -- -D warnings`
  y `cargo test --locked` desde `rust/`. Desde R3 añadir una prueba cruzada
  pequeña sin secretos ni datos privados. Reservar tiempos de producción
  para hardware fijo.
- Para revertir, retirar el selector, ejecutar el YAML de referencia con
  Julia en un destino nuevo y verificar las salidas contra R0. Conservar
  ambos manifiestos. Nunca mezclar resultados parciales de dos ejecuciones.
  No retirar Julia mientras queden consumidores como Cl2–Cl4, roles o
  supra-Laplaciana.

## Próxima acción

Abrir R0 con una red pequeña de dos períodos, una pareja cuyo signo cambie,
un aislado y un período con menos de diez activos. Añadir un caso de 51
réplicas con h = 10 para comprobar el último bloque parcial. El entregable
es una referencia ejecutable que permita revisar el primer PR de Rust.

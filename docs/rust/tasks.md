# Migración a Rust · tareas para sesiones cortas

La [propuesta de arquitectura y adopción](https://github.com/bpalas/signed-networks-cleavages/pull/4)
describe R0–R5. Esta lista permite implementar un cambio por sesión. La
[referencia R0](../../tests/rust_reference/README.md) ya está disponible.
Revisar el diagnóstico de R2 antes de iniciar R3a. Julia sigue siendo el motor
predeterminado. No se requieren datos privados.

## Instrucción para copiar

> Ejecuta únicamente R3a de docs/rust/tasks.md. Comprueba antes las
> dependencias indicadas. Lee la referencia R0 y los archivos de esa tarea.
> Trabaja en una rama propia. Conserva los resultados congelados, las APIs
> existentes y los cambios ajenos. Añade las pruebas de aceptación, ejecútalas
> y reporta archivos modificados, comandos y resultados. Si una prueba falla,
> explica la causa y deja la tarea abierta. No avances a la siguiente tarea.

Para las sesiones posteriores sustituir R3a por el identificador deseado.
Confirmar la entrega en Git antes de marcar la casilla. Usar el último
commit validado de la tarea anterior como base. Las rutas bajo `src/`
pertenecen a `rust/`. Los comandos se ejecutan desde la raíz del repo.

## R1 · Lectura

Antes de R1a comprobar `rustc --version`, `cargo --version`,
`cargo fmt --version` y `cargo clippy --version`. Se requiere Rust estable
con rustfmt y Clippy, además de Python con las dependencias de desarrollo.

- [x] **R1a · Paquete.** Requiere R0. Crear `rust/Cargo.toml`, `Cargo.lock`,
  `src/lib.rs` y `src/main.rs` con Rust estable, paquete `signed-cleavages`.
  Ignorar `rust/target/`. Implementar solo `--version` y error ante opciones
  desconocidas. Probar ambos códigos de salida en `rust/tests/cli.rs`.
  Añadir un job independiente a [CI](../../.github/workflows/ci.yml)
  con los tres comandos de calidad indicados abajo.
- [x] **R1b · Arrow.** Requiere R1a. En `src/input.rs` leer Arrow IPC file
  según [el contrato](../../shared/schema.md). Probar R0 con 11 nodos y 81
  aristas. Rechazar metadatos ausentes, nulos, bucles, índices inválidos,
  signos distintos de ±1, pesos no positivos o no finitos y duplicados
  (u,v,t). Una pareja en períodos distintos es válida.
- [x] **R1c · Grafo.** Requiere R1b. En `src/graph.rs` construir CSR simétrico
  por período y mapa local a global. Comparar con `active` del JSON.
  Esperar 90 y 72 entradas dirigidas. El nodo 3 queda fuera. Conservar el
  período de nueve activos en la lectura y excluirlo del análisis.

## R2 · Núcleos

- [x] **R2a · Conteos.** Requiere R1c. En `src/stats.rs` portar únicamente
  `antagonism_stats` de [DF4](../../julia/SignedRoles/src/df4.jl).
  Probar los casos observado y neutral de R0 y denominadores nulos.
- [x] **R2b · Permutaciones.** Requiere R2a. En `src/permutation.rs` aplicar
  las 51 permutaciones explícitas a los signos originales. Validar que sean
  biyectivas. Con los lados dados recuperar todos los conteos y las tres
  razones de cada réplica. Conservar la topología y el total de negativos.
- [x] **R2c · Búsqueda local.** Requiere R1c. En `src/pcd.rs` portar
  [la búsqueda local](../../julia/SignedRoles/src/pcd.jl) con órdenes
  inyectables. Reproducir `pcd.initial` y `pcd.orders` del JSON. Exigir
  etiquetas exactas y objetivo 40 con tolerancia absoluta de 1e−9.
- [x] **R2d · Eje.** Requiere R1c. En `src/eigen.rs` calcular el mayor
  autovalor algebraico de la matriz de signos. En R0 esperar λ = 9,
  vector unitario proporcional a los lados salvo orientación. Probar
  también una matriz con autovalor negativo de mayor módulo y un fallo
  de convergencia. Usar [axis.jl](../../julia/SignedRoles/src/axis.jl).
- [x] **R2e · Detector.** Requiere R2c y R2d. Combinar cinco reinicios y
  uno espectral. Resolver empates por primer máximo. Devolver lados −1,0,1
  y validar R0 salvo orientación. Guardar la semilla de PCD separada del
  azar de las permutaciones. Revisar paridad antes de abrir R3.

### Diagnóstico de R2 antes de R3

En [las pruebas de R2](../../rust/tests/kernels.rs), las 51 permutaciones
reproducen los estadísticos de Julia con los lados de referencia. La búsqueda
local con órdenes controlados recupera las etiquetas y el objetivo 40.
El detector recupera la partición plantada salvo orientación y λ = 9.

Al volver a detectar los bandos en las 51 permutaciones con semilla PCD 42,
coincidieron 41 particiones salvo orientación y 49 valores de `pol_e`.
La diferencia media Rust menos Julia fue −0,006194 en esta corrida.
Rust usa flujos Xoshiro propios para los reinicios y el solver espectral
emplea un vector inicial pseudoaleatorio fijo. Este diagnóstico en un solo
grafo deja abierta la equivalencia estadística. Antes de adoptar Rust,
comparar reinicios con trazas compartidas y medir la variabilidad entre
semillas en varias redes. Conservar Julia como referencia.

Para repetir el diagnóstico desde la raíz

```bash
cargo test --manifest-path rust/Cargo.toml --locked --test kernels independent_restarts -- --nocapture
```

## R3 · Réplicas y CLI

- [ ] **R3a · Resumen.** Requiere R2b. En `src/null.rs` consumir resultados
  ya calculados por bloques de 50. Probar h = 0 y 10, presupuestos de
  49, 50 y 51, empates y NaN. Reconstruir las cuatro filas de `cl1.csv`
  desde la traza, con cinco decimales y desviación muestral.
- [ ] **R3b · Paralelismo.** Requiere R2e y R3a. Integrar el detector y
  permutaciones uniformes. Asignar semillas por réplica y reducir en orden.
  Exigir igualdad entre uno y dos hilos con la misma semilla en Rust.
  Reservar la comparación entre generadores distintos para R4.
- [ ] **R3c · Salidas.** Requiere R3b y la spec del PR #4. Implementar
  `cl1` con publicación atómica de CSV, lados Arrow y manifiesto. Probar
  con R0 que solo se emiten filas del período 0, que se registra la
  exclusión y que un error no deja resultados parciales.

## Verificación y entrega

Tras R1a, ejecutar en cada cambio Rust los siguientes comandos.

```bash
cargo fmt --manifest-path rust/Cargo.toml --check
cargo clippy --manifest-path rust/Cargo.toml --locked --all-targets -- -D warnings
cargo test --manifest-path rust/Cargo.toml --locked
python -m pytest -q tests/test_rust_reference.py
```

En el PR registrar tarea, commit base, pruebas ejecutadas y limitaciones.
Para R4 y R5 detener la automatización y revisar con el equipo tolerancias,
benchmark completo y veredictos científicos según el plan del PR #4. Una
tarea de implementación no autoriza cambiar el motor predeterminado.

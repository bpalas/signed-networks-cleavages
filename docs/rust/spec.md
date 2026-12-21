# Motor Rust para clivajes en redes con signo

**Estado · propuesta para revisión.** El primer producto es una ejecución de
Cl1 en Rust comparable con Julia, desde la misma red Arrow hasta los resultados
por período. La [especificación científica](../spec.md) fija las preguntas.
Este documento define cómo preservar sus mediciones al cambiar el motor.
El [plan de migración](plan.md) ordena los PR y las decisiones de adopción.

## Alcance y frontera entre lenguajes

Python conserva la preparación de datos, las capas temáticas, los experimentos,
la corrección por comparaciones múltiples y las figuras. Rust toma el cálculo
intensivo de antagonismo de [DF4](../df4.md). Julia sigue siendo la referencia
y el motor predeterminado durante la validación. La migración de Cl2–Cl4,
la supra-Laplaciana y los roles se decide por separado. El entrenamiento de
embeddings y el clustering de textos quedan fuera de esta optimización.

Hay dos rutas de ejecución. Sustituir una deja la otra intacta.

| Ruta actual | Contrato | Propuesta |
|---|---|---|
| [Experimentos YAML](../../scripts/run_experiment.py) → [DF4](../../julia/df4.jl) → [análisis](../../scripts/df4.py) | Redes Arrow y resultados CSV | Integrar aquí Cl1 tras validar el ejecutable independiente |
| [Lotes Python](../../python/signed_roles/runner.py) → [Julia](../../julia/SignedRoles/src/batch.jl) | Manifiesto JSON y resultados Arrow | Mantener `summary`, `axis_roles` y `pcd_roles` sin cambios en la primera versión |

Proponemos un paquete Cargo en `rust/` con una biblioteca de cálculo y un
ejecutable `signed-cleavages`. Separar lectura y escritura, grafo disperso,
álgebra espectral, PCD y réplicas del nulo. Usar Rust estable, fijar
dependencias con `Cargo.lock` y medir en modo `release`. Empezar por un
subproceso por lote. Evaluar una extensión Python solo si las mediciones
atribuyen un coste relevante al intercambio de datos.

## Interfaz propuesta v1

Ejemplo de aceptación para el futuro binario, aún sin implementar.

```bash
signed-cleavages cl1 --input data/processed/synthetic/planted-static-n1000.edges.arrow \
  --out-dir results/rust-validation/static --reps 1000 --seq-h 10 \
  --null-seed 11 --pcd-seed 42 --threads 1
```

- Aceptar uno o varios `--input` con identificadores de red distintos.
  Validar el [esquema de aristas](../../shared/schema.md), metadatos,
  índices desde cero, signos, pesos y unicidad por pareja y período.
  Rechazar entradas inválidas con archivo y motivo.
- Para cada período observado, ordenar los nodos activos y conservar el mapa
  a sus índices originales. Construir la matriz simétrica dispersa de signos.
  Cl1 usa solo signos, incluso si hay pesos. Omitir períodos con menos de
  diez activos y registrar la exclusión en el manifiesto.
- Traducir explícitamente `DF4_REPS_PCD` y `DF4_SEQ_H` del experimento a
  `--reps` y `--seq-h`. Valores por defecto del ejecutable de referencia
  de 1.000 y 0. El [YAML del artículo](../../configs/experiments/df4.yaml)
  selecciona 1.000 y 10. Exigir al menos una réplica y un hilo, y umbral
  no negativo. Usar un único presupuesto de hilos para el lote.

| Archivo propuesto | Contenido y consumidor |
|---|---|
| `cl1.csv` | Mismo encabezado, orden de campos y precisión que las filas Cl1 de Julia. Una fila por estadístico y período elegible. |
| `sides.arrow` | `network_id: String`, `t: Int64`, `node: Int64`, `side: Int8`. Una fila por activo, incluidos neutrales. Es la partición observada que Cl4 debe reutilizar. |
| `run.json` | Versión del contrato, motor, commit, versión del compilador, plataforma, hashes de entradas, parámetros efectivos, semillas, hilos, exclusiones, réplicas ejecutadas, tiempos y memoria máxima. |

Encabezado de `cl1.csv`

```csv
network_id,clause,unit,statistic,obs,null_mean,null_sd,p,null,reps,n
```

Usar `cl1`, el período como `unit`, `sign_permutation_pcd` y el número de
activos como `n`. Escribir cinco decimales o `NaN`. Comparar valores sin
redondear en pruebas internas. Publicar el directorio mediante renombrado
atómico tras cerrar las tres salidas. Rechazar destinos existentes. Ante un
fallo, salir con código distinto de cero y diagnóstico en stderr. Nunca
cambiar de motor silenciosamente. Guardar datos derivados en `results/`.

## Semántica que debe conservarse

La referencia inicial es [SignedRoles en 12d5b96](https://github.com/bpalas/signed-networks-cleavages/tree/12d5b96/julia/SignedRoles/src).
Fijar el commit completo al generar los casos de prueba.

1. **Detección.** Para cada grafo, ejecutar [PCD](../../julia/SignedRoles/src/pcd.jl)
   con dos bloques y neutrales, α = 1, β = 1/n activo, máximo 50 barridos,
   cinco arranques aleatorios y uno espectral. Usar el mayor autovalor
   algebraico, asignar componentes cero al lado positivo en la inicialización
   y elegir el primer máximo del objetivo. Exportar lados −1, 0 y +1.
2. **Estadísticos.** Contar una vez las aristas con ambos extremos asignados.
   Sean I y E los conteos internos y externos, con sufijos p y n para signos
   positivos y negativos. Un denominador cero produce `NaN`.

   | Estadístico | Cálculo |
   |---|---|
   | `pol_e` | (Ip + En − In − Ep) / (Ip + In + Ep + En) |
   | `cc_pos` | Ip / (Ip + In) |
   | `cc_neg` | En / (Ep + En) |
   | `assigned_share` | activos con lado distinto de cero / activos |

3. **Nulo de procedimiento.** Aplicar [antagonism](../../julia/SignedRoles/src/df4.jl)
   sobre la red original y volver a detectar los bandos tras cada permutación
   uniforme de signos. Conservar topología y conteo global de signos por
   período. Separar el azar de las permutaciones del de PCD. Mantener fija
   la semilla de PCD entre réplicas como en Julia. Documentar generador y
   derivación de semillas por índice de réplica, independientes de los hilos.
4. **Parada y resumen.** Consumir réplicas en orden, en bloques de 50 con
   último bloque posiblemente menor. Si h > 0, parar al concluir el primer
   bloque con al menos h excedencias acumuladas de `pol_e` simulado ≥ observado.
   Con h = 0 o un observado indefinido, agotar el presupuesto. Usar las mismas
   réplicas para los cuatro estadísticos. Excluir `NaN` por estadístico antes
   de obtener `reps`, media, desviación muestral y p unilateral
   (1 + excedencias) / (1 + reps). Si el observado es `NaN`, p es `NaN`.
   Con cero réplicas válidas la media es `NaN` y con menos de dos la desviación
   es `NaN`. Registrar además la cantidad ejecutada antes del filtrado.

## Paridad y límites de interpretación

- Reproducir permutaciones, arranques y órdenes de visita **explícitos** en
  pruebas compartidas. Una semilla numérica igual puede producir secuencias
  distintas en Julia y Rust. Exigir conteos, decisiones de parada, neutrales
  y etiquetas de PCD idénticos en la repetición controlada. Comparar el
  objetivo con tolerancias absoluta y relativa de 1e−9.
- Para un autovalor líder simple, admitir error absoluto de hasta
  1e−8 × max(1, |λ|) y distancia L2 entre vectores unitarios de hasta 1e−6
  tras orientar el signo. Ante multiplicidad comparar el residuo y la
  proyección sobre el subespacio de referencia. Marcar un eje ambiguo y
  revisar cualquier cambio de bandos antes de adoptar el motor.
- Probar redes vacías, 9 y 10 activos, aislados, pesos no uniformes, un solo
  signo, empates, varios períodos y réplicas 49, 50 y 51. Exigir resultados
  idénticos del mismo binario con uno y varios hilos en la misma máquina,
  salvo metadatos de ejecución. Un fallo de convergencia invalida la corrida.
- Con azar independiente, comparar primero con h = 0 y después con h = 10.
  Registrar previamente redes, semillas, márgenes de equivalencia y potencia
  en el [plan](plan.md). Comprobar también los veredictos tras el ajuste
  múltiple. Una discrepancia sin explicación impide el cambio de motor.

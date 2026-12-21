# R0 · Referencia de Cl1 para Rust

Se congeló el comportamiento de SignedRoles en
`12d5b96cc15d4105b7093b2e2a1f2d29fd7341f7`, con Julia 1.13.5 en Linux x86_64
y el Manifest del repositorio. La versión del generador figura en el JSON.
Estas entradas son sintéticas y se pueden usar sin credenciales.

| Archivo en `golden/` | Uso |
|---|---|
| `cl1-small.edges.arrow` | 11 nodos, 45 y 36 aristas en los períodos 0 y 1. El nodo 3 queda aislado. Los pesos varían y Cl1 usa solo los signos. |
| `reference.json` | Mapa de activos, lados, conteos sin redondear, búsqueda local reproducible, caso neutral y 51 permutaciones. |
| `cl1.csv` | Salida de producción de Julia para el único período con al menos diez activos. |

Los índices de nodos, aristas y visitas empiezan en cero. Los lados se
expresan como −1, 0 y 1. En la búsqueda local `pcd` se usan las etiquetas
internas 0, 1 y 2. Aplicar cada orden de visita a un barrido de PCD con
α = 1 y β = 0,1. Comparar las etiquetas finales y el objetivo. Para cada
réplica, ordenar las parejas del período 0 por (v, u). El signo de la
arista i proviene de la posición `permutation[i]` en la lista original.
La traza fija las permutaciones y los bandos resultantes. Los órdenes de
visita corresponden a una búsqueda de prueba, no a todos los reinicios.

La red plantada agota 51 réplicas con h = 10. Un control separado con
valores constantes iguales al observado comprueba la parada al final del
primer bloque de 50. La prueba independiente reconstruye los estadísticos
y comprueba que alterar un signo, neutral o recuento invalida la referencia.

Desde la raíz, con las dependencias de desarrollo instaladas

```bash
python -m pytest -q tests/test_rust_reference.py
```

Para regenerar en carpetas temporales y comparar byte a byte con uno y dos
hilos, usar Julia 1.13.5 y el entorno indicado arriba.

```bash
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.instantiate()'
bash tests/rust_reference/verify.sh
```

Una actualización de Julia, Arrow o BLAS puede cambiar la serialización,
el generador aleatorio o la orientación del eje. Investigar diferencias
antes de actualizar la referencia. Para las siguientes tareas consultar
[el plan de ejecución](../../docs/rust/tasks.md).

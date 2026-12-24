# Estabilidad de PCD con la red fija

## Diseño exploratorio previo a las corridas

Las cuatro redes y los dos grupos artificiales por mitad del índice global
son los de [R4](r4.md). Cada ejecución mantiene el detector original de seis
inicios. Comparamos semillas de PCD, sin permutar los signos del grafo.
La unidad del diagnóstico es la red fija. Las semillas no son redes nuevas.

1. Calibrar con semillas 100–149 de ambos motores. Orientar cada partición
   respecto de la partición observada con mayor acuerdo medio con las demás
   (medoide). Un actor es inestable si su etiqueta modal, incluido el estado
   neutral, aparece en menos del 90 % de las 100 particiones orientadas.
   Repetir con 80 % y 95 % como sensibilidad. Mantener la orientación en empates.
2. Evaluar en semillas 150–199. Medir desacuerdo mínimo tras inversión
   global entre todos los pares distintos dentro de cada motor y entre los
   dos motores. Informar también cambios de neutralidad, POL_e y la fracción
   de las discrepancias que afecta a los actores marcados en calibración.
   Separar pares con diferencia absoluta de POL_e ≤ 0,005. Esta tolerancia
   descriptiva no es un margen de equivalencia estadística.
3. Recalcular Cl4 con su distribución exacta para dos grupos, descartando
   neutrales y exigiendo cinco miembros por grupo. Usar p < 0,05 por red
   estática. Comparar decisiones dentro y entre motores. Como diagnóstico,
   sustituir en Rust las etiquetas de los actores inestables por las de
   Julia, orientando cada pareja, y repetir a la inversa. Medir cuánto
   desacuerdo queda, incluyendo discrepancias nuevas. Las combinaciones
   artificiales no son soluciones de PCD.
4. Revisar por separado las semillas 42–46 de R4 con el mismo cálculo exacto.
   Un desacuerdo parecido dentro y entre motores debilitaría una explicación
   exclusiva por el lenguaje. La coincidencia no demuestra equivalencia.

## Resultados en las semillas reservadas

En las cuatro redes, el desacuerdo medio entre motores quedó entre los
dos desacuerdos medios internos. Cambiar la semilla basta para obtener
diferencias de magnitud comparable en estas redes. Las filas de la
[tabla completa](stability.csv) comparten ejecuciones. Cada red aporta
50 particiones de prueba por motor, con 1.225 pares internos por motor y
2.500 pares cruzados. Los pares son dependientes.

| Red | Dentro de Julia | Dentro de Rust | Entre motores | Actores inestables / activos | Fracción de discrepancias cruzadas en esos actores |
|---|---:|---:|---:|---:|---:|
| planted-100 | 2,37 % | 2,86 % | 2,59 % | 4 / 100 | 82,10 % |
| planted-200 | 1,04 % | 0,96 % | 0,99 % | 6 / 199 | 100 % |
| planted-300 | 4,80 % | 4,60 % | 4,71 % | 21 / 291 | 74,82 % |
| random-150 | 8,89 % | 7,70 % | 8,23 % | 27 / 150 | 79,16 % |

En planted-300, 1.881 de 2.500 pares cruzados presentan
valores cercanos de POL_e. Entre ellos, el desacuerdo es 4,50 %. En
random-150 es 6,80 % para 1.127 pares cercanos. En planted-200 todas las
diferencias cruzadas involucran el estado neutral. Una etiqueta distinta
puede significar entrada o salida de un bando además de cambio al opuesto.

## Efecto sobre el anclaje externo

En planted-100, Cl4 cambia en 1.232 de 2.500 pares cruzados (49,28 %).
Al cambiar únicamente la semilla dentro de Julia o dentro de Rust, cambia
en 616 de 1.225 pares en cada motor (50,29 %). Al igualar las etiquetas de
los cuatro actores inestables desaparecen todas las discrepancias cruzadas
en ambas direcciones. Con 80 % se seleccionan los mismos cuatro actores.
Con 95 % se seleccionan siete. Desaparecen las discrepancias originales,
pero aparecen 28 nuevas en una dirección y ninguna en la otra.
El diagnóstico no es monótono.

En random-150, con el corte de 90 %, las discrepancias pasan de 1.138 a
149 al copiar las etiquetas de Julia a Rust y a 164 en sentido inverso.
De los casos finales, 47 y 75 son nuevos. En planted-200 y planted-300
los motores coinciden siempre en Cl4 antes de intervenir. En planted-300
la sustitución incluso introduce ocho diferencias en una dirección.
Por ello no proponemos reemplazar etiquetas ni excluir esos actores.

### Cálculo exacto con dos grupos

Tras excluir neutrales, sean N los asignados, A el tamaño del primer grupo
y B la cantidad en el lado positivo. Al permutar los grupos, el número K
de positivos del primer grupo sigue una hipergeométrica (N, A, B).
Los aciertos de una orientación son H = N − A − B + 2K. Sumar la probabilidad
de todos los valores que produzcan max(H, N − H) al menos tan alto como
el observado, incluyendo empates una sola vez. Se comprobó por enumeración
en [pruebas pequeñas](../../tests/test_pcd_stability.py).

En la [revisión de R4](stability-r4.csv) persisten cuatro discrepancias de
20 con p exacto, las mismas del ejercicio sin parada con 9.999 permutaciones.
Corresponden a planted-100 (42) y random-150 (42, 43 y 46).
Los grupos por índice son un control artificial. El comportamiento de Cl4
depende también de lo cerca que esté el contraste del corte de 0,05.

## Decisión y reproducción

Conservar Julia como referencia. Antes de atribuir una rotación a un proceso
temporal, medir cuánto varían las etiquetas al repetir la detección en cada
ventana fija. Reportar el paso por neutral por separado. Este experimento
mide variación algorítmica en grafos estáticos. No calibra el ruido de
muestreo de noticias ni establece un umbral de cambio político.

El [protocolo](https://github.com/bpalas/signed-networks-cleavages/commit/09eb538)
se registró antes de las corridas. Desde la raíz, con Rust, Julia y Python
instalados y un destino nuevo, ejecutar

```bash
cargo build --release --locked --manifest-path rust/Cargo.toml
python scripts/run_experiment.py configs/experiments/pcd-stability.yaml
```

El [orquestador](../../scripts/pcd_stability.py) llama al
[detector de Julia](../../julia/stability.jl) y al binario Rust. Cada motor
produce 420 particiones. El CLI Rust ejecuta además una réplica mínima
del nulo que no entra en los resultados. Los paneles se guardan en
`results/pcd-stability/panels/`. Para recalcular las tablas sobre esos
paneles usar `python scripts/pcd_stability.py results/pcd-stability/panels --report-only`.

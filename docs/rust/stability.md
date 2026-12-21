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

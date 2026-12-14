# Validación de roles en el sintético (2026-12-14)

Redes `planted-static-n1000` y `planted-static-n50000` (`configs/synthetic.yaml`):
roles plantados 5 % organizador, 5 % disputado, 45 % periferia leal, 45 %
marginal; 10 % de nodos neutrales. Lotes `results/2026-12-14-recovery*`.

## Resultados

| Red | Lados | Regla de roles | Bloques recuperados | Neutrales | Exactitud 4 roles | Recall organizador | Precisión organizador |
|---|---|---|---|---|---|---|---|
| n=1.000 | eje | mediana (tesis) | 0,819 | 0,000 | 0,368 | 0,800 | 0,203 |
| n=1.000 | eje | corte log-grado + nulo de pureza | 0,819 | 0,000 | 0,585 | 0,840 | 0,483 |
| n=1.000 | PCD β=0,01 | mediana | 0,991 | 0,659 | 0,548 | 0,556 | 0,417 |
| n=1.000 | PCD β=0,01 | corte + nulo | 0,991 | 0,659 | 0,627 | 0,911 | 0,500 |
| n=1.000 | PCD β=1,5/n | mediana | 0,898 | 0,257 | 0,425 | 0,750 | 0,277 |
| n=1.000 | PCD β=1,5/n | corte + nulo | 0,898 | 0,257 | 0,605 | 0,896 | 0,457 |
| n=50.000 | eje | mediana | 0,870 | 0,000 | 0,401 | 0,878 | 0,181 |
| n=50.000 | eje | corte + nulo | 0,870 | 0,000 | 0,632 | 0,898 | 0,443 |
| n=50.000 | PCD β=0,01 | mediana | 1,000 | 0,974 | 0,362 | 0,257 | 0,977 |
| n=50.000 | PCD β=0,01 | corte + nulo | 1,000 | 0,974 | 0,262 | 0,339 | 0,631 |
| n=50.000 | PCD β=1,5/n | mediana | 0,943 | 0,156 | 0,430 | 0,821 | 0,221 |
| n=50.000 | PCD β=1,5/n | corte + nulo | 0,943 | 0,156 | 0,641 | 0,913 | 0,442 |

"Corte log-grado": partición en dos de log(grado) que maximiza la varianza entre
grupos (tipo Otsu). "Nulo de pureza": test unilateral por nodo de p(i) contra
300 permutaciones de signos con lados fijos (α=0,05).

## Lectura

1. **β de PCD no es invariante a escala.** El umbral para entrar a un bloque es
   p(i) ≥ β(2s+1) (D14 de la tesis), así que crece con el tamaño del bloque. Con
   β=0,01, calibrado para bloques de 40-100 actores, el 97 % de los nodos queda
   neutral en n=50.000. Con β=1,5/n la tasa de neutrales baja a 16-26 % (plantado:
   10 %) y PCD recupera bloques mejor que el eje (0,90-0,94 frente a 0,82-0,87).
2. **Los cortes en la mediana fallan cuando los roles no están repartidos
   50/50.** Obligan a que la mitad de los nodos sea de alto grado; aquí solo lo es
   el 10 %. La precisión del rol organizador queda en ~0,2 (4 de cada 5
   "organizadores" no lo son).
3. **La regla alternativa mejora en todas las combinaciones con β razonable**:
   exactitud 0,59-0,64 frente a 0,37-0,43 y precisión de organizador ~0,45 frente
   a ~0,2, con recall ≥ 0,84.
4. **PCD es sensible a la semilla en grafos sin eje claro.** En el grafo de
   paridad `planted-300` (κ=0,06) reinicios sueltos terminan entre f=228 y
   f≈408; con 5 reinicios la semilla 42 de la tesis da 361 y otras semillas
   ~400. Con 50 reinicios y arranque desde el eje se alcanza siempre el óptimo
   de la tesis o uno mejor.

## Límites

- El sintético favorece la regla alternativa por diseño (roles desbalanceados);
  con roles 50/50 la mediana no estaría en desventaja.
- El nulo de pureza permuta signos, justo el tipo de nulo que critican Gallo et
  al. (2024); debe rehacerse con el nulo de máxima entropía signado.
- La regla alternativa está evaluada en un script de análisis, aún no en el
  paquete Julia.

## Implicancias para la tesis

Los roles de la tesis (p. ej. Boric organizador u objeto) usan cortes en la
mediana. β=0,01 es adecuado para sus bloques (40-100), pero la regla de la
mediana y los 5 reinicios merecen una prueba de sensibilidad.

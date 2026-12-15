# Plan: qué tan común es el clivaje (2026-12-15)

Pregunta del paper: en qué fracción de redes signadas, y en qué dominios,
aparece un clivaje más allá del nulo SCM-FT.

## 1. Corpus de 30–50 redes

KONECT y Netzschleuder tienen decenas de redes signadas `[verificar]`. Ya hay
lectores para edgelist, Pajek por ventanas y GraphML. Prioridad no política:

- Cerebro: la red por defecto contra las redes de tarea (anticorrelación).
  Es la mejor candidata a un clivaje no político. Necesita fMRI de HCP (con
  licencia) u OpenNeuro (abierto) `[verificar]`.
- Acciones individuales y otros mercados, para ver si el clivaje financiero
  se generaliza más allá de FF49.
- Ecología: redes de mutualismo y competencia (pocas y chicas).
- Slashdot, Epinions y Reddit, como contraste (se espera eje débil).

## 2. Definición operativa (tres criterios, como en la tesis)

- **Antagonismo**: λ₁ sobre el nulo SCM-FT (razón y z).
- **Núcleo**: organizadores o núcleo coherente que no se explican por grado
  (p_norm contra el nulo).
- **Persistencia**: solo redes temporales; lados del eje estables entre
  ventanas.

Cada red queda en una de cuatro clases: clivaje, eje sin clivaje, sin
estructura o **indeterminada**.

## 3. Potencia como parte del resultado

Una red con pocas aristas libres en el nulo es indeterminada, no "sin
clivaje" (`docs/null-power.md`). Sin esa clase, la prevalencia sale sesgada
hacia abajo. El umbral se calibra con `julia/power_calibration.jl`: redes
Chung-Lu con eje plantado de fuerza β, ruido de signo y grupos desiguales;
mide potencia (z > 2) contra la fracción de aristas libres. Hecho: bajo 40 % de
aristas libres la red es indeterminada (`docs/power-and-axes.md`).

## 4. k grupos

El eje principal supone dos bandos. Para k > 2:

- Número de valores propios de A sobre el borde del espectro de las muestras
  del nulo (cada uno es un eje adicional significativo); k̂ = ejes + 1.
- Comparar con PCD / partición k-balanceada (Doreian–Mrvar) `[verificar]`.
- Primer conteo en `docs/power-and-axes.md`: el Senado tiene dos ejes.
- Reportar k̂ por red; una red con k̂ > 2 se describe por sus bloques, no por
  un solo eje.

## 5. Interpretar los lados

Cuando aparece el eje, decir qué separa: en FF49, qué industrias quedan en
cada lado (cíclicas contra defensivas); en el Senado, partidos (falta la
afiliación).
Hecho para FF49: defensivas contra cíclicas y materias primas
(`docs/finance-sides.md`).

## Orden sugerido

1. Grilla de calibración (barata, ya escrita).
2. k̂ sobre las redes actuales (reusa las muestras del nulo).
3. Lados de FF49 (sin datos nuevos).
4. Descargar KONECT/Netzschleuder y correr todo en lote.

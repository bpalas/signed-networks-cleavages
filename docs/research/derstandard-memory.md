# DerStandard · Memoria del conflicto y cambio de bandos

**El eje de 2019 anticipa coincidencias en las dos secciones políticas durante
los doce trimestres siguientes.** La evidencia de cambio a fines de 2021 admite
tanto una aceleración gradual como un salto. Ambos análisis son exploratorios.

## ¿Cuándo se fortalece la división y entre quiénes?

[Fraxanet y colaboradores (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11655294/)
ya describieron el alza general y el descenso posterior a 2019 con estos votos.
El informe paralelo del experimento 09 aporta una pista exploratoria para
**septiembre de 2015**. Entre personas sin vecinos comunes, el acierto subió
10 puntos al seguir a las mismas mil personas. Con un eje común para todo
el panel, el aumento fue de 17 puntos cuando ambos integrantes de la pareja
ya tenían un bando claro, de 12 cuando solo uno lo tenía y de 7 cuando
ninguno lo tenía.

Ese informe no se reprodujo aquí. **A fines de 2021** medimos cuánto cambiaron
los bandos entre trimestres. Es una medida distinta del aumento del acierto
en 2015. Además, dos personas sin votos en común pueden compartir vecinos.

## ¿Se sostiene la predicción en parejas nuevas?

Reunimos la [primera tanda](derstandard-persistence.csv) y la [ampliación](derstandard-persistence-extra.csv)
del estudio de [persistencia](derstandard-persistence.md). Para cada par de secciones
reservadas se estimó una partición con las otras cuatro en enero–marzo de 2019.
Se evaluó en usuarios muy activos en ambos períodos que, como pareja, no habían
votado ningún comentario en común en las seis secciones de ese trimestre.
Pudieron coincidir antes o después. Los votos se fechan por el comentario.
El acierto balanceado agrupa observaciones de pareja y comentario.

Aplicamos Holm a las 48 pruebas juntas. Exigimos además de un valor p ajustado
≤ 0,05 una ventaja de al menos dos puntos sobre las permutaciones de bandos
por actividad y tasa negativa, y superar la regla de frecuencias individuales.
Esta exigencia adicional para parejas nuevas se definió tras ver los datos.

| Sección | Trimestres que cumplen | Ventaja mínima sobre permutaciones | Ventaja mínima sobre frecuencias |
|---|---:|---:|---:|
| Nacional | 12/12 | 10,91 pp | 14,06 pp |
| Internacional | 12/12 | 7,35 pp | 9,12 pp |
| Web | 12/12 | 3,09 pp | 5,84 pp |
| Deportes | 8/12 | 1,32 pp | 0,98 pp |

[44 de 48 pruebas](derstandard-memory.csv) cumplen el criterio. Los trimestres comparten usuarios.
Falta comprobar el resultado en estas mismas parejas con márgenes fijos de
votante y comentario, el control del análisis general.

## ¿Distingue el detector un salto de una aceleración?

En [80 simulaciones por escenario](derstandard-memory-sim.csv) repetimos
el [análisis de cambio](../../scripts/derstandard_breaks.py) con 1.500 personas,
13 trimestres, presencia de 70 %, error de 5 % por mitad y 300 remuestreos
por trayectoria. El estudio empírico usó 1.000. En cada transición una persona
vuelve a sortear su bando con probabilidad h y cambia con probabilidad h/2.
Las tres trayectorias comparten semillas y la misma media de h (3,32 %).

| Trayectoria de h | Detecciones en la última fecha admisible | Efecto medio allí |
|---|---:|---:|
| Constante | 0/80 | 0,06 pp |
| Aumento cúbico del 1 al 9,5 % | 80/80 | 4,73 pp |
| Pulso del 15 % en la transición 11 de 12, tasa constante en las demás | 80/80 | 4,68 pp |

La última fecha admisible deja dos trimestres desde el corte. El criterio exige
un efecto adicional de al menos dos puntos a igual distancia temporal y una
banda simultánea del 95 % por encima de cero. Ambos escenarios de cambio
reproducen la magnitud [observada en 2021 T4](derstandard-breaks.csv)
(4,55 y 5,02 puntos). El detector por sí solo no identifica un salto abrupto.
Las simulaciones ilustran esa ambigüedad sin estimar su causa en el foro.

## Reproducción

Desde la raíz del repositorio, con el entorno Python del proyecto. El programa
solo lee los dos CSV de persistencia hasta marzo de 2022. Según el informe
paralelo, la [reserva posterior](derstandard-history.md) ya se abrió en otra
rama. Para confirmar la pista de 2015 hacen falta datos independientes.

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.derstandard_memory
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m pytest -q tests/test_derstandard_memory.py
```

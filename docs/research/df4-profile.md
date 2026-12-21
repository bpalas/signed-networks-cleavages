# DF4 · ¿Cuánto queda de cada cláusula al descontar el azar?

[Seguimiento con márgenes y grados fijos](cl2-conditional.md).

Propuesta exploratoria sobre [DF4](../df4.md) de la tesis, capítulos 3 y 4.
Conservamos su interpretación gradual. El nuevo perfil separa magnitud, evidencia
y cobertura. No sustituye el veredicto histórico del repositorio.

## Del eje predictivo a las cláusulas

- **Cl1, antagonismo.** POL_e frente al mismo detector PCD reestimado tras
  permutar signos sobre las aristas fijas. La predicción fuera de muestra por
  sí sola no mide frustración. Para interpretar los dos bandos también conviene
  revisar CC+, CC− y fracción asignada en los archivos locales del motor.
- **Cl2, alineación.** Align en la capa retirada frente a permutar sus signos.
  En esta implementación se agrupan los períodos, se suma el peso con signo
  por pareja y se ajusta PCD con las otras capas. El acierto es ordinario.
  En el [experimento anterior](axis-continuity.md) las diagonales de B son
  análogas por ventana, con acierto balanceado y otro detector.
- **Cl3, persistencia.** Correlación absoluta de posiciones espectrales y
  acuerdo binario tras orientar los signos, ambos sobre actores comunes.
  Se permutan los signos en cada ventana y se vuelven a estimar los ejes.
  Los B cruzados miden transferencia entre ventanas. G mide cuánto se pierde
  al intercambiar los ejes. Ninguno contrasta por sí mismo un realineamiento.
- **Cl4, anclaje.** Concordancia con categorías externas frente a permutar sus
  etiquetas entre actores elegibles. Usar los propios bandos como etiquetas
  sería circular. En esta prueba solo contamos con partidos en el Senado.

## Propuesta estadística

Para cada indicador j, unidad u y variante v calculamos el exceso en su escala
original y la distancia en desviaciones nulas.

$$\Delta_{juv}=T_{juv}-\bar T^0_{juv},\qquad Z_{juv}=\Delta_{juv}/s^0_{juv}.$$

Si la desviación publicada es cero, Z queda vacío. Las salidas Rust tienen
cinco decimales. Un Z grande puede reflejar un nulo extremadamente concentrado.
Usamos la cola empírica unilateral con corrección de una réplica para p.
El [detalle](profile-units.csv) conserva el q de BH histórico por variante,
cláusula e indicador. Para resumir magnitudes tomamos la variante más débil
en cada unidad, luego la mediana entre unidades para cada indicador por separado.

$$D_j=\operatorname{mediana}_u\min_v\Delta_{juv}.$$

Para contrastar una cláusula exigimos evidencia simultánea en sus indicadores
y en ambas variantes de la misma unidad. Usamos el máximo de sus p crudos
como prueba de intersección-unión. En una cláusula con m unidades evaluables
pedimos mayoría estricta, incluso cuando m es par. Para r = piso(m/2) + 1
usamos la conjunción parcial de Bonferroni

$$p_u=\max_{j,v}p_{juv},\qquad p_{may}=\min(1,(m-r+1)p_{(r)}).$$

Aquí el subíndice (r) indica el r-ésimo menor p de las unidades. Bajo la
hipótesis de menos de r efectos, al menos m−r+1 nulos son verdaderos. Si el
r-ésimo p cae bajo el umbral, al menos uno de ese conjunto también lo hace.
La cota de la unión permite dependencia entre unidades si los p individuales
son válidos. Véase [Benjamini y Heller, 2008](https://doi.org/10.1111/j.1541-0420.2007.00984.x).
Aplicamos Holm entre cláusulas evaluables de cada red al 5 %. El ajuste
no cubre la selección de redes ni las decisiones exploratorias posteriores.
Un período único permite probar Cl1, sin réplica temporal. No hay promedio
entre cláusulas y las ausentes no reciben cero.

## Resultado exploratorio en seis redes

[Resumen reproducible](profile-clauses.csv). D en escala original, redondeado.
En negrita las cláusulas que superan Holm. Un guion indica falta de medición.

| Red | Cl1 POL_e | Cl2 Align | Cl3 correlación | Cl3 acuerdo | Cl4 concordancia |
|---|---:|---:|---:|---:|---:|
| Senado de EE. UU. | **0.721** | **0.422** | **0.892** | **0.315** | **0.423** |
| Chile RED-V5 | **0.326** | **0.222** | **0.386** | **0.362** | — |
| Asamblea General ONU | **0.034** | **0.026** | 0.813 | 0.000 | — |
| MovieLens 1M | **0.004** | **0.008** | — | — | — |
| Bitcoin Alpha | **0.070** | — | 0.005 | −0.041 | — |
| Bitcoin OTC | **0.139** | — | 0.047 | 0.040 | — |

El Senado y Chile comparten Cl1–Cl3 bajo estas decisiones. Las capas del
Senado son tipos de trámite. En Chile, previsión y seguridad superan el nulo
en ambas variantes, además del conjunto residual heterogéneo. Cl2 agrupada
no garantiza alineación en cada ventana.

La ONU muestra el problema del techo. Sin centrar, las cuatro transiciones
tienen acuerdo 1 con media nula 1. Centrando, solo una aporta evidencia
de acuerdo sobre el nulo. La estabilidad de posiciones puede coexistir con
una partición binaria poco informativa. En Bitcoin Alpha el acuerdo 2011–2012
es 91.21 % frente a 98.05 % nulo en la versión aditiva. Un exceso negativo
describe la dirección, sin prueba de cola inferior.

En MovieLens el exceso mediano de alineación pasa de 0.79 a 10.42 puntos
porcentuales al centrar. La evidencia estadística se mantiene y la magnitud
depende del procesamiento. El [contraste con frecuencias individuales](cross-domain.md)
plantea una referencia más exigente. En las redes proyectadas permutar aristas
rompe la dependencia entre parejas de una misma votación o película. La
siguiente prueba debe aleatorizar las matrices actor × objeto antes de
proyectar, conservando participación y márgenes de respuesta, y volver a
ajustar el detector. Para G se necesita además un nulo con eje estable.

## Datos y reproducción

- [Voteview](https://voteview.com/data), congresos 115–117. Votos efectivos
  1 y 6 de senadores, con identificador de iniciativa. Nominaciones PN y resto.
  Para Cl4 se usan partidos del período con al menos cinco miembros asignados.
- [ONU](un-transfer.md), 1995–2019, cinco quinquenios, resoluciones completas
  de un solo tema y votos sí/no. [MovieLens](cross-domain.md), 293 usuarios
  con al menos 15 valoraciones en cada uno de seis géneros principales,
  calificaciones 3 tratadas como ausentes. Sin secuencia temporal.
  En las tres proyecciones sumamos productos de respuestas por pareja,
  con y sin restar la media por objeto entre respuestas observadas.
- [Chile](chile-v5.md), tres cuatrienios 2014–2025, titulares de previsión,
  seguridad y resto. Se agrega por artículo y luego por pareja, tema y bloque.
  Se comparan todas las relaciones y el subconjunto marcado quote_verbatim.
  Este filtro no valida los signos extraídos.
- [Bitcoin Alpha](https://snap.stanford.edu/data/soc-sign-bitcoin-alpha.html)
  y [OTC](https://snap.stanford.edu/data/soc-sign-bitcoin-otc.html), años
  completos 2011–2014. Descartamos magnitudes y dirección. Comparamos suma
  de signos por pareja y año con prioridad al negativo ante desacuerdo.

Se omiten empates. Cl1 y Cl3 usan la red de signos por período, Cl2 conserva
pesos hasta agrupar las parejas. Las variantes comparten datos y no equivalen
a réplicas independientes. El motor ejecutó 199 réplicas en Cl1 y 999 en las
demás, sin parada secuencial. La resolución mínima de p es 0.005 y 0.001.

Desde la raíz con el entorno Python instalado, usar un directorio nuevo.

```bash
cargo build --release --locked --manifest-path rust/Cargo.toml
for d in alpha otc un movies senate public-summary; do
  python -m scripts.df4_profile "$d" results/profile-run
done
# Opcional con acceso al corpus privado
python -m scripts.df4_profile chile results/profile-run
python -m scripts.df4_profile summary results/profile-run
python -m pytest tests/test_df4_profile.py
```

Los insumos y resultados individuales permanecen en directorios ignorados.
Los dos CSV publicados contienen únicamente estadísticas agregadas.

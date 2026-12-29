# Estudio 13 · Resultado

**Bajo este generador y los umbrales del estudio, solo la Corte con señal fuerte cumple los criterios de identificación.** Las divisiones alternativas se fuerzan casi ortogonales. La [auditoría de giros libres](../../paper/priorities.md) explica por qué cambia la lectura si se permite coincidencia accidental. La potencia es la fracción media de pares verdaderos recuperados. El error de familia es la probabilidad de declarar al menos un par incorrecto. [Protocolo previo](../../paper/identification.md). Los votos son simulados sobre la participación y los márgenes reales. No se calculó la transferencia real en Europa.

| Sistema | Potencia, $\theta$ = 1 / 2 / 4 | Error de familia sin división / giro / mixto | Destinos con movimiento en ambos temas | Veredicto |
|---|---|---|---:|---|
| Corte Suprema | 0,2 % / 48,9 % / 97,7 % | 0 % / 0 % / 0 % | 100 % | Identificable si la división es fuerte |
| ONU | 0 % / 0 % / 0 % | 0 % / 0 % / 0 % | 13 % | No identificable |
| Parlamento Europeo | 3,5 % / 28,9 % / 36,5 % | 0 % / 2–3 % / **30 %** | 100 % | No identificable |

Mínimo de potencia, 80 %. Máximo de error, 10 %. Hubo 100 réplicas por condición, y 60 en Europa. El cambio de peso, que se informa aparte, se declara como transferencia en el 3 % de las familias de la Corte, el 0 % de la ONU y el 63 % de Europa.

- **Europa depende del corte.** Con $\theta=4$ la potencia es 32 % en 2021, 75 % en 2022 y 3 % en 2023. No se ha estudiado la causa, ni la del 30 % de error en el escenario mixto.
- **La ONU real no encaja.** Dos pares pasaron con votos reales, aunque la potencia simulada es nula. En el par de economía y derechos humanos, ni $\theta=16$ reproduce el exceso observado. Esta implementación de dos bandos y márgenes fijos no reproduce esos votos. No usar esos pares como evidencia principal.
- **Giro o cambio de peso.** En la Corte, la memoria del eje los separa con un AUC de 0,71. La [definición propuesta](../../paper/definition.md) mejora ese punto.
- **Comprobaciones.** El panel común da la misma decisión en los 90 pares publicados. En la Corte, con $\theta=4$, usar 160 barridos del simulador en vez de 40 da 97 % y 99 % de potencia (20 réplicas).

Tablas: `power-*.csv`, `support-*.csv`, `mechanism-*.csv` y `panel-check.csv`.

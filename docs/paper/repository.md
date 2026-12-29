# Cómo pasar de una pregunta a una figura

Las [tres prioridades](priorities.md) ordenan los próximos contrastes. La [especificación](../spec.md) fija la pregunta común. El [registro](claims.md) separa los resultados de las hipótesis pendientes. El [piloto judicial](../studies/scotus/README.md) ofrece un ejemplo completo. Las rutas previas se mantienen para reproducir los estudios históricos.

## Reproducción mínima

Para empezar con el [control sintético del estudio 15A](../studies/cleavage/README.md), seguir el [README en español](../../README.md#reproducir-el-estudio-15a) o [en inglés](../../README.en.md#reproduce-study-15a). La [guía de trabajo](../../CLAUDE.md) mantiene las tres contribuciones y las reservas de datos.

### Piloto judicial

Desde la raíz en Linux o WSL con Python 3.11 o posterior, en un entorno nuevo,

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev,climate]"
.venv/bin/python -m pytest tests/test_cleavage_pilot.py
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml --dry-run
.venv/bin/python scripts/run_experiment.py configs/experiments/cleavage-pilot.yaml
```

Las pruebas sintéticas funcionan sin red. La primera reproducción empírica requiere descargar SCDB o disponer del archivo verificado en caché. El piloto funciona en Python. Para el conjunto completo de pruebas y el DF4 histórico, seguir también la [instalación de Julia](../../README.md#setup). Para ejecutar también las pruebas del foro se necesita el extra `derstandard`. La [integración continua](../../.github/workflows/ci.yml) ejecuta Ruff, pytest y las pruebas de Julia.

## Estructura del trabajo

| Ruta | Responsabilidad | Ejemplo |
|---|---|---|
| `docs/paper/` | Afirmación, protocolo fechado en Git, decisión, versiones y reservas | [Protocolo 11](pilot.md) |
| `python/signed_roles/builders/` y `scripts/` | Adaptar fuente y conservar unidades antes de proyectar | [Votos crudos por caso](../../scripts/vote_replication.py) |
| `python/signed_roles/` y `julia/SignedRoles/src/` | Estimadores reutilizables y contratos de datos | [Geometría](../../python/signed_roles/geometry.py) · [Esquema Arrow](../../shared/schema.md) |
| `scripts/studies/` | Fijar cortes, ajustar con historia, puntuar, ejecutar nulos y resumir | [Piloto judicial](../../scripts/studies/cleavage_pilot.py) |
| `configs/experiments/` | Declarar entradas, parámetros y pasos repetibles | [Configuración](../../configs/experiments/cleavage-pilot.yaml) |
| `tests/` | Casos conocidos, errores de identificación y barreras contra filtraciones | [Pruebas del piloto](../../tests/test_cleavage_pilot.py) |
| `scripts/figures/` | Renderizar únicamente desde tablas agregadas | [Ventaja conjunta](../../scripts/figures/cleavage_transfer.py) |
| `results/<estudio>/` | Salidas locales, registros y `run.json` con versión y comandos | [Ejecutor](../../scripts/run_experiment.py) |
| `docs/studies/<fuente>/` | Informe, tablas y figuras revisadas para difusión | [Resultados judiciales](../studies/scotus/README.md) |
| `docs/research/` | Evidencia acumulada, protocolos previos, fallos y auditorías | [Estado](../research/status.md) |

## Qué incluir en la siguiente PR experimental

1. Declarar G1–G6 según corresponda. Fijar fuente y versión, exposición previa, unidad indivisible, panel, temas, cortes, pronóstico, rivales, nulo, cobertura mínima, incertidumbre y criterio de abandono. Para confirmación registrar la huella de datos y código y documentar toda apertura.
2. Verificar que un cambio de votos o actores en los destinos deje intactas las estimaciones históricas. Conservar casos sin eje, sin contraste o sin movilidad. Mostrar cuántos actores, objetos y particiones distintos sustentan cada resumen.
3. Ejecutar en una copia limpia y guardar el manifiesto. Revisar permisos y publicar solo agregados autorizados. Mantener fuentes, identificadores, asignaciones, anotaciones individuales y credenciales fuera de Git.
4. Enlazar protocolo, tablas, figura y conclusión desde el registro. Comunicar fallos y análisis añadidos después de observar los resultados. Evitar renombrar retrospectivamente un piloto como confirmación.

## Secuencia propuesta del manuscrito

| Pieza | Pregunta que responde | Estado |
|---|---|---|
| Figura 1 | ¿Cómo pueden dos redes igual de polarizadas conservar o intercambiar los bandos? | [Ejemplo de cuatro actores](../research/cleavage.md) y casos sintéticos |
| Figura 2 | ¿Cuántos ejes ordenan las capas y cuáles sobreviven al recambio? | [Cota geométrica](../spec.md) y [controles de identificación](../research/structural-memory/README.md). [Calibración parcial](../studies/identification/README.md) |
| Figura 3 | ¿Qué pasa al ocultar dos áreas y todo el futuro? | [Corte Suprema](../studies/scotus/transfer.svg) y [ONU](../studies/un/README.md). Comparar el soporte de los nulos |
| Figura 4 | ¿Cuándo añade valor la memoria a intensidad, tasas y actividad? | [Pronósticos en la ONU](../studies/un/reliability.svg). Ninguna extensión supera a la media histórica en estos cortes |
| Tabla de alcance | ¿Dónde hay anclaje externo, potencia y soporte para parejas nuevas? | [Contraste histórico](../research/predictive-memory.md) y [revisión de integraciones](integration.md) |

La propuesta de contribución mínima es distinguir intensidad, geometría y persistencia con controles falsables. Si falla G4, el manuscrito debe mostrar dónde deja de funcionar la predicción y retirar la afirmación de ganancia incremental.

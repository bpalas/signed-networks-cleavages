# Guía para trabajar en signed-networks-cleavages

Estudiamos cuándo distintos conflictos comparten un eje de división y cómo cambia en el tiempo. Chile v5 es el caso de partida. Escribe las notas científicas en español y conserva el idioma del código y de cada documento que edites.

## Al retomar una tarea

1. Lee el [estado](docs/research/status.md), las [preguntas y criterios](docs/research/questions.md) y la nota del experimento. El [roadmap](docs/roadmap.md) enlaza los hitos.
2. Consulta las subtareas abiertas de [A · temas](https://github.com/bpalas/signed-networks-cleavages/issues/16) y [B · investigación](https://github.com/bpalas/signed-networks-cleavages/issues/17). GitHub Issues registra prioridad, dependencias y cierre. La evidencia y las decisiones quedan en el repositorio.
3. Comprueba la rama y los cambios locales con `git status -sb`. Revisa las PR abiertas y su rama base antes de implementar. Algunas dependen de otras. Verifica qué llegó a `main` y qué existe solo en una propuesta. Si no tienes acceso a GitHub, indica qué pudiste comprobar localmente.
4. Trabaja en una rama acotada a la tarea. Enlaza el número de Issue en la PR. Usa `Refs #N` para avances parciales y `Closes #N` solo si se cumplen todos los criterios de esa subtarea.

## Cómo se conectan los frentes

- **A** parte del [piloto](docs/research/topic-pilot.md) y la [guía de ejecución](docs/research/edge-topics.md). Revisa la corrección de la [PR 3](https://github.com/bpalas/signed-networks-cleavages/pull/3) antes de comparar cohesión o semillas. Conserva separadas las lecturas ciegas de 100 extractos, los 300 casos del diccionario y la validación independiente. Un agente no sustituye a un lector humano.
- **B** puede avanzar con simulaciones y controles sobre el [piloto por titulares](docs/research/chile-v5.md). Revisa la [PR 12](https://github.com/bpalas/signed-networks-cleavages/pull/12) antes de repetir el análisis de parejas nuevas. C1 y C2 son preguntas sobre eje común y evolución. Cl1–Cl4 son las cláusulas de [DF4](docs/df4.md).
- **A8 precede a B6 y B7.** Registra temas, exclusiones, ventanas y reglas de decisión antes de consultar el rendimiento predictivo. Separa artículos completos antes de agregar aristas. Identifica las ventanas reutilizadas y el uso de años futuros en el descubrimiento. Distingue evidencia exploratoria, independiente e insuficiente.

## Entorno y código

Desde la raíz en Linux o WSL, usa el entorno existente si está disponible. La integración continua usa Python 3.12 y Julia 1.x. Para un entorno nuevo sigue el [README](README.md#setup).

- Python construye datos en `python/signed_roles/builders/` y coordina las ejecuciones. Consulta el [esquema Arrow](shared/schema.md). Los estimadores de referencia están en `julia/SignedRoles/src/`. Comprueba la paridad con `tests/parity/` al portar métodos de la tesis.
- Usa `scripts/` para entradas de consola y `configs/experiments/` para configuraciones. Revisa los extras `topics` y `clustering` de `pyproject.toml` antes de instalar dependencias opcionales. Sigue la guía de ejecución para elegir CPU o GPU.
- Para cambios de código ejecuta las pruebas específicas y los controles pertinentes de CI. Informa qué quedó sin ejecutar y por qué.

```bash
.venv/bin/ruff check python scripts tests
.venv/bin/python -m pytest -q
julia --project=julia/SignedRoles -e 'using Pkg; Pkg.test()'
```

## Datos y cierre

El repositorio es público. Guarda datos privados solo en rutas ignoradas como `data/raw/`, `data/interim/`, `data/processed/` y `results/`. Verifica la ruta con `git check-ignore`. Evita publicar tokens, textos, formularios, claves y asignaciones individuales en commits, Issues o registros. Si falta el corpus, usa datos sintéticos para comprobar el código e identifica la validación empírica pendiente.

En la nota del experimento registra versión de los datos, muestra y exclusiones, comando, configuración, semillas, control, resultado agregado, incertidumbre y limitación principal. Actualiza el estado y el roadmap cuando cambie una decisión o se alcance un hito. Antes de entregar revisa el diff, verifica enlaces y deja en la Issue la evidencia de cierre o el siguiente paso pendiente.

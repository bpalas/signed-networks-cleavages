# 01c · ¿Un eje del pasado anticipa signos de parejas inéditas en DerStandard?

Réplica de [01b](../01-precision.md) con los foros de DerStandard: entrenar en un
trimestre y pronosticar acuerdos y conflictos del siguiente entre personas que nunca
habían coincidido desde 2013.

| Documento | Contenido |
|---|---|
| [protocol.md](protocol.md) | Hipótesis y reglas, fijadas antes de calcular pronósticos |
| `results.md` | Pendiente. Faltan seis de las 35 ventanas móviles (2020T4–2022T1) y el informe |
| [data.md](data.md) · [audit.csv](audit.csv) | Esquema, transformaciones y calidad |
| [metrics.csv](metrics.csv) · [coverage.csv](coverage.csv) · [curves.csv](curves.csv) | Piloto, coincidencia entre evaluadores |
| [metrics-voter-author.csv](metrics-voter-author.csv) · [coverage-voter-author.csv](coverage-voter-author.csv) · [curves-voter-author.csv](curves-voter-author.csv) | Relación dirigida votante → autor |
| [temporal-results.csv](temporal-results.csv) | Ventanas móviles 2013T3–2022T1 |
| [topic-transfer.csv](topic-transfer.csv) | Transferencia entre temas |
| [rules.json](rules.json) | Hiperparámetro y umbral elegidos en validación |
| [figures/](figures/) | Figuras |

En los CSV, `rule` es `zero` (umbral cero) o `selected` (elegido en validación).
`scope` es `common` (mismas parejas para todos) u `own` (cobertura propia del modelo).
`tp`, `fp`, `fn`, `tn` toman el acuerdo como clase positiva. Las columnas `_low` y
`_high` son intervalos del 95 %. `gain_vs_X` es la diferencia en la menor precisión
frente al modelo X elegido.

## Reproducir

Requiere Julia. Ocupa unos 16 GB y usa hasta 8 GB de RAM.

```bash
pip install -e ".[dev,derstandard]"
python -m scripts.fetch_derstandard
python -m scripts.derstandard_parquet
python -m scripts.derstandard_audit
python -m scripts.derstandard_01c_data
python -m scripts.derstandard_01c pilot
python -m scripts.derstandard_01c directed
python -m scripts.derstandard_01c temporal
python -m scripts.derstandard_01c topics
python -m scripts.plot_derstandard_01c
python -m pytest -q tests/test_derstandard_01c.py
```

`pilot` debe ejecutarse antes que `temporal`, que toma de él el τ elegido.
`temporal` se reanuda si se interrumpe.

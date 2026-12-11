# Dónde viven los datos

Nada de `data/` ni `results/` se versiona. Todo se regenera con los scripts de
`scripts/` a partir de `configs/`.

```
data/
  raw/<dominio>/            descargas sin tocar + <archivo>.source.json (url, fecha, sha256, licencia)
  interim/<dominio>/        tablas limpias intermedias (p. ej. retornos en parquet)
  processed/<dominio>/      redes en el contrato de shared/schema.md
    <id>.edges.arrow        aristas (u, v, sign, weight, t)
    <id>.nodes.arrow        etiquetas
    <id>.truth.parquet      solo sintéticos: bloque, rol, theta y pureza plantados por nodo y periodo
    <id>.periods.parquet    solo temporales: fechas, n.º de aristas y fracción negativa por periodo
results/<batch_id>/         manifest.json + results.arrow de cada lote Julia
```

Reglas:

- `raw/` es inmutable: si la fuente cambia, se descarga con otro nombre.
- Cada descarga pasa por `signed_roles.sources.fetch`, que deja el registro de
  procedencia; sin `.source.json` no hay dato.
- Un dominio nuevo = un builder en `python/signed_roles/builders/`, un YAML en
  `configs/` y un script `scripts/build_<dominio>.py`.
- En WSL el repo vive en el disco de Linux (`~/projects`); leer datos desde
  `/mnt/c` es varias veces más lento.

## Redes construidas

| Dominio | Config | Redes | Notas |
|---|---|---|---|
| Sintético | `configs/synthetic.yaml` | estática n=1.000, temporal n=1.000 × 20 periodos, estática n=50.000 | Roles plantados en el plano grado × p_norm; verdad en `.truth.parquet` |
| Finanzas | `configs/finance_ff49.yaml` | 49 industrias Fama-French, semestres desde 1990 | Se quita el modo de mercado (1.er componente principal) y se filtran correlaciones con Fisher z + Benjamini-Hochberg (FDR q=0,05). Variante `-bonferroni` (α=0,01) para sensibilidad: deja semestres tranquilos con 2-15 aristas |

## Decisiones abiertas de finanzas

- Quitar solo el modo de mercado o también los modos sectoriales (filtrado
  por matriz aleatoria, Marchenko-Pastur).
- Ventana semestral (comparable con la tesis) frente a ventanas móviles con
  solapamiento.
- Paso a acciones individuales del S&P 500: requiere una fuente de precios con
  términos que permitan uso en investigación `[verificar]`.

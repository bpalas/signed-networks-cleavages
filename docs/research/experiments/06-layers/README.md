# 06 · Temas como capas: banco de ensayos rápidos

> **Exploratorio.** Sirve para descartar ideas en minutos. Nada de lo que sigue confirma un
> clivaje. Lo que valga la pena se escribe como protocolo y se evalúa una vez en datos nuevos.

**Pregunta.** ¿La división aprendida en unos temas predice acuerdos y conflictos en otro?

**Diseño.** Se aprende en una ventana y se pronostica el signo de cada pareja en la siguiente.
Los umbrales, los pesos y las configuraciones salen de ventanas anteriores a la de prueba. Cada
tema y ventana pesa igual. Los intervalos remuestrean personas y no recogen el entrenamiento.

| Dataset | Personas | Ventanas | Capas |
|---|---|---|---|
| DerStandard | 1.000 más activas del entrenamiento | semestres, 2013–2022 | seis secciones |
| Chile v5 (privado) | actores del listado | bienios, 2014–2025 | ocho, por palabras del titular, **sin validar** |
| ONU | países | quinquenios, 1980–2019 | seis asuntos |
| Parlamento Europeo | eurodiputados | años, 2019–2024 | códigos OEIL |
| Birdwatch | participantes | bimestres, 2021 | cinco, por palabras. Muy pocos votos por tema |
| MovieLens | usuarios | películas al azar | géneros. **Control sin política** |

## 1 · ¿Los temas comparten una división?

Eje aprendido con igual cantidad de votos en el mismo tema o en los demás (AUC, 0,50 es azar).
La última columna compara los temas reales con seis repartos al azar de los artículos.

| Dataset | Mismo tema | Los demás | Temas reales menos temas al azar |
|---|---:|---:|---:|
| Chile | 0,63 | 0,63 | −0,1 a 0,4 puntos |
| DerStandard, cuatro temas | 0,67 | 0,62 | 0,6 a 1,0 |
| Parlamento Europeo | 0,74 | 0,68 | 1,5 a 1,6 |
| ONU | 0,86 | 0,70 | 5,7 a 5,8 |
| MovieLens | 0,60 | 0,57 | 0,7 a 0,8 |

En Chile los temas son intercambiables. Las capas del titular aciertan solo el 62 %, pero
[ese error no alcanza para explicarlo](../07-chile-validation/README.md). En la ONU cada asunto conserva su división, en parte quizá porque hay
resoluciones que se repiten cada año.

## 2 · ¿Cuándo se alinean?

DerStandard, mismas 1.000 personas en todos los semestres (al menos 161 votos en cada uno):

| Semestre pronosticado | Mismo tema | Los otros tres | Señal recuperada |
|---|---:|---:|---:|
| 2013 S2 | 0,61 | 0,57 | 61 % |
| 2015 S1 | 0,61 | 0,54 | 33 % |
| 2016 S2 | 0,70 | 0,68 | 90 % |
| 2019 S1 | 0,71 | 0,68 | 89 % |
| 2022 S2 | 0,61 | 0,58 | 75 % |

La alineación salta entre 2015 y 2016 y se mantiene en buena parte. Después de 2019 cae sobre todo
la fuerza de la división. No se identificó una causa. El panel son personas que siguieron activas.

## 3 · ¿Ayuda un modelo más complejo?

Se probaron 15 configuraciones: cinco conjuntos de variables con regresión logística, dos bosques,
cuatro XGBoost y cuatro redes. AUC en ventanas de prueba:

| Dataset | Referencia | Logística | XGBoost | Red | Bosque | Mezcla |
|---|---:|---:|---:|---:|---:|---:|
| Chile, inéditas | 0,72 | 0,73 | 0,70 | 0,72 | 0,73 | 0,73 |
| DerStandard, inéditas | 0,75 | 0,77 | 0,76 | 0,76 | 0,76 | 0,77 |
| Parlamento Europeo | 0,87 | 0,88 | 0,88 | 0,88 | 0,89 | 0,90 |
| ONU | 0,88 | 0,94 | 0,94 | 0,93 | 0,94 | 0,94 |
| MovieLens | 0,69 | 0,71 | 0,70 | 0,72 | 0,71 | 0,72 |

La referencia usa el signo pasado de la pareja, la tendencia de cada persona y los vecinos comunes.
**El eje no mejora el pronóstico:** sumarlo a la referencia cambia el AUC menos de medio punto en
los cinco datasets. Sirve para medir la alineación. «Inéditas» son parejas sin un voto común en
la ventana de entrenamiento. Pudieron coincidir antes.

## 4 · Dentro y entre bandos

Bandos según el eje de la ventana de entrenamiento. Conflictos detectados por la mezcla de modelos:

| Dataset | Conflictos en el mismo bando | Detectados | Conflictos entre bandos | Detectados |
|---|---:|---:|---:|---:|
| Chile | 32 % | 17 % | 65 % | 90 % |
| DerStandard | 17 % | 29 % | 35 % | 65 % |
| Parlamento Europeo | 6 % | 24 % | 33 % | 56 % |
| ONU | 2 % | 53 % | 19 % | 72 % |

Los archivos `*-classifiers.csv` traen lo mismo para seis clusters y todas las métricas.

## 5 · Datos perturbados

AUC de la regresión logística al dañar los votos de entrenamiento. Las parejas de prueba no cambian.

| Dataset | Original | 20 % de signos alterados | 80 % de votos borrados |
|---|---:|---:|---:|
| Chile | 0,73 | 0,68 | 0,67 |
| DerStandard (2019 S1–2020 S1) | 0,78 | 0,64 | 0,75 |
| Parlamento Europeo | 0,88 | 0,86 | 0,88 |
| ONU | 0,94 | 0,87 | 0,92 |
| MovieLens | 0,71 | 0,67 | 0,66 |

En DerStandard y la ONU importa más la calidad del signo que la cantidad de votos.

## Reproducción

Con todos los núcleos libres, cada dataset tarda entre 2 segundos y 2 minutos por comando.

```bash
uv pip install -e ".[bench,derstandard]"
python -m scripts.layer_bench      # *-matrix, *-cells y *-models.csv
python -m scripts.layer_models     # *-validation, *-classifiers y *-perturbed.csv
python -m scripts.layer_shuffle    # *-topics.csv
python -m scripts.layer_panel      # derstandard-panel.csv
```

Los votos individuales quedan en `data/interim`, fuera de Git. Aquí solo hay agregados.

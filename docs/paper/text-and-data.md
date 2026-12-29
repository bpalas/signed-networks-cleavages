# Segundo artículo · De textos a capas de conflicto en Chile

**Pregunta.** ¿Cómo cambia la geometría de una división cuando sus temas se infieren del texto y la clasificación es imperfecta?

El [primer artículo](../spec.md) comienza con temas suministrados por cada fuente. En Chile v5 una arista firmada depende además de la extracción de actores y de la interpretación de su relación. La contribución posible es un protocolo auditable, acompañado de datos redistribuibles cuando los derechos lo permitan.

## Orden de trabajo

1. **Separar artículos antes de estimar.** Agrupar duplicados y versiones de una noticia. Mantener texto, actores, fecha y signo como campos distintos. Auditar por separado la identidad de ambos actores, dirección y signo de la relación. Ver [auditoría del corpus](../research/corpus-audit.md).
2. **Medir el error temático.** Validar la [taxonomía v1](../research/policy-layers.md) con dos lectores independientes en 220 extractos. Conservar acuerdo previo a conciliación, kappa, matriz de errores y cobertura. Aplicar el criterio ya definido de 24/30 por capa central. Los 100 casos del [piloto abierto](../research/topic-pilot.md) tienen otra finalidad.
3. **Congelar A8 antes de B6 y B7.** Registrar temas elegibles, exclusiones, modelo y fecha, umbrales, períodos, soporte y reglas antes de consultar la predicción. Mantener signos, afiliaciones y resultados fuera de la selección temática. Tratar como exploratorias las versiones corregidas tras leer textos de años futuros.
4. **Propagar incertidumbre.** Comparar etiquetas humanas, taxonomía y agrupación abierta sobre el mismo soporte. Estimar el error por tema y período en muestras de validación. Remuestrear artículos completos y etiquetas plausibles, reajustar los ejes y medir el cambio en dimensión, memoria y transferencia. Registrar casos mixtos, sin etiqueta y sin predicción.
5. **Validar la transferencia.** En ventanas posteriores evaluar por separado temas retenidos y parejas nuevas, con las mismas definiciones y rivales del [registro](claims.md). Las [ventanas ya analizadas](../research/chile-v5.md) sirven para desarrollo. La cobertura de los controles de afiliación requiere su propio denominador.

## Propuestas metodológicas para el artículo de Chile

Las propuestas de las [PR 36](https://github.com/bpalas/signed-networks-cleavages/pull/36) y [37](https://github.com/bpalas/signed-networks-cleavages/pull/37) se conservan como diseños de trabajo. Siguen pendientes la lectura humana independiente, la calibración con el patrón de observación de Chile y la decisión de A8 antes de B6 y B7. Las ventanas ya exploradas mantienen ese carácter.

- **A1 y A5.** Los [métodos candidatos](../research/topic-methods.md) y el [protocolo de calidad](../research/topic-quality.md) permiten contrastar la taxonomía v1 con agrupaciones abiertas. El [emparejamiento por Jaccard](../../python/signed_roles/topic_stability.py) mide cuánto varían los grupos al cambiar la semilla. La [prueba sintética](../../tests/test_topic_stability.py) comprueba el emparejamiento. La precisión temática requiere una evaluación humana separada.
- **B1 y B2.** La [pregunta de transferencia](../research/contribution.md) y las [reglas de evidencia](../research/b2-evidence.md) proponen cinco contrastes para un par de temas. El [plan B2](../../configs/experiments/chile_b2_v1.yaml) parametriza la [decisión sobre resultados agregados](../../python/signed_roles/b2.py). El [ejemplo de potencia](../../scripts/b2_power.py) genera una [tabla teórica](../research/b2-power.csv) bajo independencia y equilibrio de signos. Estimar la potencia en Chile exige reproducir las dependencias entre actores y artículos. Se incluyen pruebas de la [decisión](../../tests/test_b2.py) y del [cálculo binomial](../../tests/test_b2_power.py).

## Entrega pública condicionada a derechos

Preparar una ficha por fuente con licencia, procedencia, período, transformaciones, cobertura, exclusiones, sesgos y riesgo de reidentificación. Versionar el esquema, código, instrucciones de reconstrucción y evaluación agregada. Incluir ejemplos sintéticos para ejecutar la cadena sin acceso al corpus. Revisar derechos sobre texto y derivados antes de ofrecer cualquier tabla por artículo o actor. Si la licencia impide redistribución, publicar la receta y los agregados permitidos. Conservar localmente noticias, extractos, claves, formularios individuales y datos con acceso restringido.

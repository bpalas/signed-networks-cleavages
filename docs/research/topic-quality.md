# A5 · Protocolo de calidad temática v1

**Alcance.** Regla prospectiva para elegir configuraciones en A3 y A4 y
priorizar lectura en A6–A8. Ya conocemos el piloto de 5.000 documentos.
Los cortes nuevos son decisiones operativas propuestas para las siguientes
corridas. No se han calibrado contra la precisión humana ni son pruebas de
significación. Versionar cualquier cambio con su motivo antes de mirar signos.

## Panel y corridas

Congelar la lista de documentos, el subconjunto de ajuste y la separación
por artículo. Usar la misma muestra en todas las configuraciones. Aplicar
semillas 7, 17, 27, 37 y 47 al ajuste estocástico, conservando el panel.
Registrar versión del corpus, huella del panel, revisión del modelo,
preprocesamiento, semilla, dispositivo, tiempo y memoria. Aislar las etapas y
cachés. Si faltan documentos o corridas, suspender la comparación. Para estudiar
sensibilidad al muestreo repetir después con otros artículos y evaluar sobre
un panel común intacto. Cambiar semillas solo mide variación del algoritmo.

## Métricas y reglas

| Medida | Cálculo | Uso |
|---|---|---|
| Cobertura bruta | Documentos asignados / total del panel. Informar también ruido, número de grupos y proporción del mayor entre asignados. | Mostrar por corrida. El ruido permanece en el denominador. |
| Concentración | Máximo de documentos distintos con un actor / documentos del grupo. Un actor cuenta una vez por extracto. | Retomar el filtro del piloto de hasta 25 %, al menos 30 actores y presencia en los tres cuatrienios. Mantener aparte los temas emergentes. |
| Estabilidad | Emparejar grupos por Jaccard de documentos en las diez parejas de semillas. Para cada grupo de cada corrida calcular la mediana de sus cuatro coincidencias y su mínimo. | Exigir mediana ≥ 0,60 y mínimo ≥ 0,40. Mostrar sensibilidad moviendo ambos cortes ±0,10. |
| Cobertura estable | Documentos en grupos que pasan concentración, actores, períodos y estabilidad / total del panel. | Métrica principal para priorizar métodos. Informar mediana y rango de las cinco corridas. |
| Interpretación | En una muestra independiente, proporción de artículos cuyo extracto concuerda con el asunto congelado tras conciliación. Ambiguos cuentan como fallos. | En A8 exigir ≥ 80 % sobre al menos 30 artículos distintos por tema, uno por artículo. Publicar intervalo de Wilson del 95 % y acuerdo previo. Con menos muestra, dejar pendiente. |

Los límites de 0,60 y 0,40 favorecen una mayoría compartida típica y
penalizan una corrida que pierde casi todo el grupo. El 80 % limita a uno de
cada cinco los errores observados. Con 24 de 30 aciertos el intervalo de Wilson
es aproximadamente 63–90 %, por lo que superar el filtro no garantiza una
precisión poblacional del 80 %. No usar los ocho ejemplos por grupo de la
lectura inicial para aplicar esta regla.

**Emparejamiento.** Para cada par de corridas maximizar la suma de
J(A,B) = |A ∩ B| / |A ∪ B| con correspondencia uno a uno. Excluir la etiqueta
−1 como candidato. Los documentos que pasan de un grupo a ruido persisten
en la unión. Un grupo sin pareja recibe cero. Para ambas direcciones usar
la misma solución de asignación, ordenando corridas por semilla y grupos por
su primer documento. Ante empates registrar la versión de SciPy. El
[código](../../python/signed_roles/topic_stability.py) devuelve los puntajes
de ambos paneles y resume la mediana y el mínimo con `seed_stability`. Conservar además las tablas de cruces para distinguir
fragmentación y fusión. Si todo es ruido la cobertura estable es cero.

Como diagnóstico global, usar también [agreement](../../python/signed_roles/topic_metrics.py)
con las mismas filas en el mismo orden. Informar Rand ajustado e información
mutua normalizada sobre el panel y sobre los asignados en ambas corridas,
junto con la fracción asignada en común y el acuerdo sobre ruido. Un gran
bloque de ruido compartido puede inflar el acuerdo global incluso si cambia
la composición de los temas de interés.

**Ejemplo sintético.** Un grupo con documentos a, b, c y d se divide en
{a,b} y {c,d}. Solo puede emparejarse con una mitad y obtiene 0,50. Si sus
cuatro coincidencias son 1, 0,50, 0,50 y 0, la mediana es 0,50 y el mínimo
es 0. Se excluye aunque las cinco corridas asignen todos los documentos.
Renombrar grupos sin cambiar miembros produce 1.

## Elección y controles

1. Ordenar por mediana de cobertura estable. Si ninguna configuración tiene
   al menos dos grupos elegibles en cuatro de las cinco corridas, declarar
   insuficiencia para la comparación conjunta. Excluir del ranking las que
   incumplan esa condición.
2. Considerar empatadas las configuraciones a dos puntos porcentuales o
   menos del máximo. Este margen evita elegir por diferencias pequeñas.
   Preferir menor tiempo mediano en el mismo hardware, luego menor memoria
   máxima y finalmente el identificador de configuración en orden léxico.
   Repetir con margen cero y señalar si cambia el resultado. Para revisión
   usar la corrida de cobertura estable más próxima a la mediana, con al
   menos dos grupos elegibles, y desempatar por menor semilla.
3. Informar diversidad de los ocho términos principales, exceso de
   similitud coseno dentro del grupo frente al panel y concordancia con el
   diccionario. Comparar cohesión solo dentro del mismo espacio vectorial.
   Estos diagnósticos comparten información con el ajuste. No sumarlos
   al criterio principal. Registrar actores compartidos por tema en A7.
4. Congelar candidatos y reglas de fusión antes de la muestra independiente.
   Si una fusión cambia los grupos, recalcular sus filtros. Si quedan menos
   de dos temas validados, detener C1 para ese panel. No rescatar temas
   según su rendimiento predictivo. El solapamiento y la potencia para C1
   y C2 se evalúan aparte según B2.

## Reproducción

Desde la raíz, ejecutar `.venv/bin/python -m pytest tests/test_topic_stability.py`.
Las [pruebas](../../tests/test_topic_stability.py) verifican la asignación,
ruido, cambios de etiqueta, divisiones y paneles incompatibles. La comparación
de cinco corridas y la validación humana corresponden a los experimentos
posteriores. No se han ejecutado con datos privados en esta revisión.

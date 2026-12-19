# ¿Cuándo se transfiere una división entre capas?

## Diseño fijado antes de calcular el acierto en cine

Buscamos una regularidad estructural comparable entre dominios. Los mismos
actores responden a distintos objetos agrupados en categorías. Estimamos
una bipartición desde cinco categorías y predecimos si dos actores dan la
misma respuesta en la sexta. La unidad de predicción es una pareja en un
objeto reservado. La estadística promedia primero las dos clases de pares y
después los objetos. Mantenemos el [control condicional](margins.md) que
preserva participación, totales individuales y totales por objeto.

**Nuevo dominio.** MovieLens 1M de GroupLens. Se inspeccionó cobertura, sin
estimar los ejes. Los seis primeros géneros por volumen al asignar cada
película a su primera etiqueta son acción, aventura, comedia, crimen, drama
y terror. La asignación es operativa y puede depender del orden alfabético.
Exigimos al menos diez calificaciones de cada género por usuario, contando
también los neutros para elegir el panel. Codificamos 4–5 como favorable,
1–2 como desfavorable y 3 como indeterminado. Exigimos al menos 30 respuestas
binarias por película dentro del panel. Excluimos películas unánimes del
acierto. El muestreo selecciona usuarios activos, sin usar el sentido de sus
calificaciones para seleccionarlos. Solo se publican agregados.

**Comparación principal.** Repetir la transferencia contemporánea en las seis
exclusiones de cine. Aplicar Holm al 5 % por familia. Comparar con las
ventanas ya publicadas de ONU y Corte. Reportar diferencias frente al control,
incluso cuando sean pequeñas. Verificar sensibilidad con dos grupos disjuntos
de usuarios obtenidos por permutación de semilla 848 y mitades de igual
tamaño salvo redondeo, exigiendo 15 respuestas por película. Corregir las
doce comparaciones de mitades conjuntamente. Las mitades comparten películas.

**Hipótesis auxiliar.** Para cada exclusión, calcular la alineación cuadrática
media entre los cinco ejes de entrenamiento. Comparar su orden con el de la
ventaja condicional dentro de cada ventana mediante Spearman descriptivo.
Los seis casos no son independientes. Si la relación cambia de signo, la
alineación interna por sí sola no es una regla predictiva fiable.

El alcance es C1. La concentración temporal de las calificaciones y su carácter
voluntario impiden inferir persistencia o antagonismo social de esta comparación.

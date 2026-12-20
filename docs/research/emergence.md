# De conflictos locales a un eje compartido

## Diseño previo al barrido

Extender el [piloto de recuperación](recovery.md) a alineación continua.
Tres capas de entrenamiento y dos nuevas de prueba por horizonte. Signos
binarios directos, sin votos proyectados. Cada actor tiene un bando común
equiprobable. Cada capa lo conserva con probabilidad $(1+q)/2$. Las aristas
de cada capa son una muestra uniforme sin reemplazo, de grado medio $d$.
Invertir el producto de los bandos locales con probabilidad $e$. Por paso
temporal, conservar el bando común con probabilidad $(1+\rho)/2$. Todas las
innovaciones son independientes entre actores. Las dos capas de cada horizonte
comparten la misma trayectoria común.

Estimar una única bipartición por el signo del primer vector propio de la
suma regularizada de las tres adyacencias de entrenamiento. Medir acierto
simple por arista con medio punto por abstención. Comparar con el eje común
verdadero y con copiar los bandos verdaderos de la primera capa. Estimar el
promedio de ambas pruebas y también su mínimo. Medir incertidumbre sobre
redes independientes. El acierto simple difiere del balanceado por objeto
de los [datos de votación](joint.md).

Probar n de 128 y 512, d de 2 y 6, e de 0,10 y 0,25, q desde 0 hasta 1 en
pasos de 0,1. Usar 100 réplicas por celda y horizontes 0, 1 y 3 con
persistencia 0,8. Para cada tamaño, grado y error, registrar el primer q
de la grilla que alcanza 55 % de acierto medio contemporáneo y se mantiene
por encima o igual en los valores mayores. Es un criterio operativo de
cinco puntos sobre azar, elegido para describir el barrido. Compararlo con
el límite del eje conocido y comprobar la ley de decaimiento temporal.

# Redes públicas: primera corrida (2026-12-14)

Builders en `python/signed_roles/builders/public.py`, configuración en
`configs/public.yaml`, lote `results/2026-12-14-public-first` (`axis_roles` y
`pcd_roles` con β=1,5/n, 10 reinicios y arranque desde el eje; `null_reps=300`,
`null_lambda_reps=100`).

Redes dirigidas simetrizadas: signo de la suma de los signos de ambas
direcciones; los pares que se cancelan se descartan; peso = |suma|.

| Red | Dominio | Nodos | Aristas | Fracción negativa |
|---|---|---|---|---|
| Bitcoin OTC | Confianza comercial | 5.881 | 21.134 | 0,137 |
| Bitcoin Alpha | Confianza comercial | 3.783 | 13.876 | 0,083 |
| Wikipedia RfA (agregada) | Votación entre pares | 11.256 | 169.076 | 0,219 |
| Wikipedia RfA por año (2004-2013) | ídem | 11.229 | 174.320 | 0,221 |
| CollecTRI humano | Regulación génica | 6.874 | 59.671 | 0,147 |

CollecTRI se bajó desde OmniPath (`datasets=collectri`, licencia académica):
64.516 filas, 1.201 reguladores; 22.773 filas tienen un complejo como regulador
(p. ej. `JUN_FOS`) y aquí cada complejo es un nodo. decoupler los colapsa en
AP1/NFKB y el artículo reporta 43.175 interacciones; la diferencia viene de eso
y de la versión `[verificar]`. Decisión abierta.

## Resultados

| Red | κ | λ₁ / λ₁ nulo | z de λ₁ | Organizador (nulo) | Disputado | Periferia leal | Marginal |
|---|---|---|---|---|---|---|---|
| Bitcoin OTC | 0,39 | 1,070 | 12,8 | 4,4 % | 22,4 % | 3,4 % | 69,8 % |
| Bitcoin Alpha | 0,41 | 1,027 | 4,3 | 1,8 % | 25,1 % | 1,5 % | 71,5 % |
| Wikipedia RfA | 0,21 | 1,015 | 5,2 | 1,6 % | 46,8 % | 0,4 % | 51,2 % |
| CollecTRI | 0,32 | 1,039 | 12,5 | 2,0 % | 34,2 % | 0,2 % | 63,6 % |
| FF49 trimestre top-150 (referencia) | 0,38 | ~1,30 | — | — | — | — | — |

Porcentajes sobre nodos elegibles (grado ≥ 5), lados del eje. Con lados de
PCD los roles cambian menos de 1 punto.

## Lectura

1. **El eje existe pero es débil una vez descontados los grados positivos.**
   λ₁ supera al nulo solo entre 1,5 % y 7 % (finanzas: ~30 %). El z es
   significativo porque las redes son grandes, no porque el efecto lo sea.
   Gran parte de lo que parece polarización en estas redes se explica por la
   propensión de cada nodo a recibir o dar signos positivos.
2. **Los organizadores son raros**: 1,6-4,4 % de los nodos elegibles tiene
   pureza significativa y grado alto. Los nodos de grado alto son en su
   mayoría "disputados" (pureza no distinguible del nulo).
3. **Wikipedia RfA por año**: el exceso sobre el nulo se apaga con el tiempo
   (λ₁/λ₁ nulo 1,02 en 2006-07, 0,99 en 2012-13; z de 4,4 a −0,6) y la
   fracción de disputados cae de ~0,52 a 0,11. Sugiere que la comunidad de
   votantes se volvió menos alineada en bloques, pero son diferencias chicas.

## Cautelas

- En redes grandes y con hubs, el vector propio principal puede localizarse en
  unos pocos nodos de grado alto; entonces λ₁ mide hubs, no un eje global.
  Falta medir la localización (razón de participación inversa de u).
- Una arista por par tras simetrizar pierde la reciprocidad (A confía en B pero
  B desconfía de A); quedan descartados los pares que se cancelan.
- El nulo fija grados positivos por nodo; un efecto pequeño contra él no
  implica ausencia de balance estructural, sino que el balance que hay se
  explica en gran parte por heterogeneidad nodal.
- La potencia del test depende de la fracción de aristas libres del nulo
  (Bitcoin 31–40 %, Wikipedia RfA 84 %, CollecTRI 68 %, Yeast 0 %). Ver
  `docs/null-power.md`.

## Localización del eje (2026-12-14)

Razón de participación PR = 1/Σu⁴ (u normalizado), como fracción de n: cuántos
nodos sostienen efectivamente el vector propio.

| Red | PR/n | Masa de u² en el 1 % superior | λ₁ / √d_max | Spearman(|u|, grado) |
|---|---|---|---|---|
| Bitcoin OTC | 0,017 | 0,60 | 1,7 | 0,62 |
| Bitcoin Alpha | 0,025 | 0,54 | 1,9 | 0,68 |
| Wikipedia RfA | 0,031 | 0,39 | 3,4 | 0,87 |
| CollecTRI | 0,017 | 0,55 | 3,5 | 0,76 |
| Sintético n=50.000 | 0,012 | 0,48 | 1,6 | 0,61 |
| FF49 (trimestres) | 0,24-0,49 | 0,06-0,19 | 2-4 | 0,8-1,0 |

El eje está localizado en las redes públicas (lo sostienen 100-350 nodos),
pero el sintético de 50.000 nodos lo está igual y aun así su eje supera al
nulo en 45 %. λ₁ queda bastante por encima de √d_max, así que no es una
estrella aislada sino un núcleo de hubs.

Prueba directa: quitar los nodos de mayor grado y recalcular λ₁/λ₁ nulo (40
muestras del nulo; el corte por cuantil arrastra empates, por eso n baja más
de lo nominal).

| Red | Completa | Sin top 1 % | Sin top 5 % |
|---|---|---|---|
| Bitcoin OTC | 1,070 | 1,128 | 1,000 |
| Bitcoin Alpha | 1,026 | 1,009 | 1,000 |
| Wikipedia RfA | 1,015 | 1,009 | 1,016 |
| CollecTRI | 1,039 | 0,968 | 0,973 |
| Sintético n=50.000 | 1,451 | 1,543 | 1,161 |

**Lectura.** Quitar hubs no destapa un eje escondido en las redes públicas: el
cociente se queda en ~1. En el sintético el eje sobrevive. La debilidad del eje
contra el nulo no es entonces un artefacto de localización en hubs; es un rasgo
de estas redes. Sigue siendo posible que un operador que no se localiza
(Bethe Hessian signado o laplaciano normalizado) encuentre estructura de
bloques que la matriz de adyacencia no ve.

## Bethe Hessian signado (2026-12-14)

`julia/SignedRoles/src/bethe.jl`: H(r) = (r²−1)I − rA + D, r = √(⟨d²⟩/⟨d⟩ − 1)
(Saade, Krzakala y Zdeborová 2014; forma signada del modelo de bloques
censurado `[verificar]`). Se compara el menor valor propio μ_min observado con
el de muestras del nulo (30; 10 en n=50.000), con el mismo r.

| Red | μ_min observado | μ_min nulo (media ± de) | Exceso relativo | PR/n (BH / adyacencia) | Acuerdo de lados con el eje |
|---|---|---|---|---|---|
| Sintético n=1.000 | −27,4 | −0,7 ± 1,5 | — (nulo ≈ 0) | 0,128 / 0,054 | 0,94 |
| Sintético n=50.000 | −115,0 | −0,1 ± 0,2 | — (nulo ≈ 0) | 0,076 / 0,012 | 0,96 |
| Bitcoin OTC | −220,1 | −197,6 ± 1,8 | 11 % | 0,035 / 0,017 | 0,99 |
| Bitcoin Alpha | −169,5 | −162,9 ± 1,2 | 4 % | 0,043 / 0,025 | 1,00 |
| Wikipedia RfA | −1.074 | −1.056 ± 3,3 | 1,7 % | 0,057 / 0,031 | 0,99 |
| CollecTRI | −1.426 | −1.352 ± 6,6 | 5,5 % | 0,026 / 0,017 | 0,99 |

Exceso relativo = (μ_nulo − μ_obs) / |μ_nulo|. Recuperación de bloques en el
sintético: Bethe Hessian 0,856 y 0,890 frente a eje 0,819 y 0,870.

**Lectura.** El Bethe Hessian se localiza menos (PR/n 1,5-6 veces mayor) y
recupera algo mejor los bloques plantados, pero confirma lo mismo: en el
sintético el nulo no tiene estructura (μ_min ≈ 0) y el observado sí; en las
redes públicas el nulo ya produce valores propios muy negativos (la
heterogeneidad de grados y signos basta) y lo observado los supera solo en
2-11 %, con el mismo orden que el cociente λ₁/λ₁ nulo (OTC > CollecTRI >
Alpha > RfA). La partición coincide con la del eje en 99-100 %. La debilidad
del eje frente al nulo no depende del operador.

## Siguiente

- Comparar con los resultados publicados de Gallo et al. en redes comunes
  (Bitcoin, Wikipedia, redes génicas) para validar el nulo `[verificar cuáles
  usaron]`.
- Decidir el tratamiento de complejos en CollecTRI.

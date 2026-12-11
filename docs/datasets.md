# Catálogo de redes signadas públicas (paper PLOS Complex Systems)

> Borrador 2026-12-11. Objetivo: aplicar la capa analítica (eje dominante,
> roles organizador/objeto, alineación con subestructuras, persistencia, todo
> contra nulos de máxima entropía signados) a redes de dominios distintos.
> Plazo de envío: 19-mar-2027. Los tamaños son los que reporta cada fuente;
> varían entre versiones. Licencias marcadas `[verificar]` no se confirmaron.

## Prioridad A: famosas, descarga directa, listas para usar

| Red | Dominio | Signo | Tamaño | Temporal | Fuente | Licencia |
|---|---|---|---|---|---|---|
| Bitcoin OTC | Confianza en comercio | confianza −10..+10 | 5.881 n / 35.592 a | Sí | SNAP `soc-sign-bitcoin-otc` | `[verificar]` |
| Bitcoin Alpha | Confianza en comercio | ídem | 3.783 n / 24.186 a | Sí | SNAP `soc-sign-bitcoin-alpha` | `[verificar]` |
| Wikipedia RfA | Votación entre pares | apoyo/oposición | 10.835 n / 159.388 a | Sí (votos fechados) | SNAP `wiki-RfA` | `[verificar]` |
| Slashdot Zoo | Social | amigo/enemigo | 82.144 n / 549.202 a | No | SNAP `soc-sign-Slashdot090221` | `[verificar]` |
| Epinions | Confianza entre consumidores | confía/desconfía | 131.828 n / 841.372 a | No | SNAP `soc-sign-epinions` | `[verificar]` |
| Reddit hyperlinks | Conflicto entre comunidades | sentimiento del post (±1) | 55.863 n / 858.490 a | Sí (2014-2017) | SNAP `soc-RedditHyperlinks` (Kumar et al., WWW 2018) | `[verificar]` |

Acceso agregado: KONECT clasifica redes con peso `signed`; el paquete
`netgamut` busca en KONECT y Netzschleuder con filtro `signed=True`.

## Prioridad B: requieren construir la red

| Red | Dominio | Cómo se arma | Por qué interesa | Riesgo |
|---|---|---|---|---|
| Correlaciones S&P 500 | Finanzas | Precios diarios → correlación por ventana → signo | Pregunta espejo de la tesis: ¿las crisis (2008, COVID) reconfiguran el eje? Literatura activa (Ferreira et al. 2021; preprint 2026 sobre pérdida de balance) | Hay que fijar ventanas y umbral; la fuente de precios necesita revisar términos |
| Regulación génica E. coli | Biología | RegulonDB / Shen-Orr: activación (+) / represión (−) | Gallo et al. 2024: las redes biológicas son muy frustradas. ¿Hay núcleo organizador igual? | Confirmar columna de signo en el archivo; licencia académica `[verificar]` |
| CollecTRI | Biología (humano y otros) | Regulones TF-gen signados de 12 recursos | Escala mayor, multi-organismo | Licencia por recurso `[verificar]` |
| Conectividad funcional HCP | Neurociencia | fMRI en reposo → correlación entre regiones | Literatura 2026 sobre balance en cerebro (Di Vece et al., PRR; Saberi et al., Front. Netw. Physiol.) | Requiere aceptar términos de uso de HCP; decisiones de preprocesamiento |
| Tatoosh (lecho de mejillones) | Ecología | Red de interacciones tipificadas (+/−) | Única red ecológica signada curada que apareció | Pequeña (110 taxones); Dryad `10.5061/dryad.39jv1` |
| Correlates of War | Relaciones internacionales | Alianzas (+) / disputas (−) | Clásico de balance | Vuelve a la política; descartar salvo como control |

## Prioridad C: pequeñas, solo para validar

- Tribus de las Tierras Altas de Nueva Guinea (16 nodos): referencia
  canónica de balance, útil para comprobar que el método recupera la
  partición conocida.
- Modelo de bloques signado sintético con roles plantados: única forma de
  saber si `p_norm` recupera organizadores y objetos verdaderos.

## Propuesta de set para el paper

1. Sintético con roles plantados (validación).
2. Wikipedia RfA y Reddit hyperlinks (sociales, temporales).
3. S&P 500 (finanzas, crisis).
4. Regulación génica (biología, red frustrada).
5. Élite chilena (texto, el caso de la tesis).

Cubre cinco dominios, tres con dimensión temporal para probar persistencia.

## Pendiente

- Verificar licencias y descargar (pedir permiso antes de cada descarga).
- Definir qué significa "organizador" en redes de correlación y regulación.
- Implementar el nulo de máxima entropía signado (Gallo et al. 2024; STP de
  Hao et al.) antes de correr los dominios.

## Fuentes

- SNAP: https://snap.stanford.edu/data/
- Reddit hyperlinks: https://snap.stanford.edu/data/soc-RedditHyperlinks.html
- KONECT: http://konect.cc/networks/ · netgamut: https://github.com/mapequation/netgamut
- Gallo et al. 2024: https://arxiv.org/pdf/2303.07023
- STP: https://pmc.ncbi.nlm.nih.gov/articles/PMC11068007
- Finanzas: https://arxiv.org/pdf/2608.12023 · https://pmc.ncbi.nlm.nih.gov/articles/PMC8190088
- Cerebro: https://arxiv.org/html/2508.00542 · https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12855509/
- Regulación: https://github.com/saezlab/collectri · https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4702833/
- Tatoosh: https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1004330
- Revisión redes signadas 2025: https://arxiv.org/html/2511.17247v2

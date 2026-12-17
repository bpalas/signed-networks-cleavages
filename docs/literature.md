# Literatura reciente (2024–2026)

Revisión hecha el 2026-12-16 para ubicar el paper. Varias fuentes se leyeron
solo en parte (resumen o fragmentos del HTML); las marcadas [verificar] hay que
leerlas completas antes de citarlas.

Conclusión: la literatura trata balance y polarización. Nadie formaliza un
clivaje de varias cláusulas (antagónica, alineada, persistente, anclada; DF4
de la tesis) ni lo compara entre dominios con la política como control. Dos
revisiones recientes nombran ese hueco como problema abierto.

## 1. La conclusión depende del nulo

- Gallo, Garlaschelli, Lambiotte, Saracco, Squartini. *Testing structural
  balance theories in heterogeneous signed networks*. Communications Physics
  7, 154 (2024). [arXiv:2303.07023](https://arxiv.org/abs/2303.07023).
  Extienden los ERG a redes con signo, con restricciones globales o locales.
  "The nature of balance crucially depends on the null model". Las redes
  biológicas salen muy frustradas con cualquier nulo. Detalle de nulos y
  datos [verificar].
- Gallo, Garlaschelli, Squartini. *Assessing frustration in real-world signed
  networks: a statistical theory of balance*. Physical Review Research 6,
  L042065 (2024). [arXiv:2404.15914](https://arxiv.org/abs/2404.15914).
  Teoría estadística del balance; contradice la lectura determinista.
- *Proper network randomization is key to assessing social balance*
  ([PMC11068007](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11068007/)).
  Nulo STP que conserva topología y grados con signo [verificar autores].
- Vaccario, Górski, Andres, Mariani, Hołyst. *Structural balance in complex
  networks: from measurement to dynamics, emergence and implications*.
  [arXiv:2611.21963](https://arxiv.org/abs/2611.21963), nov 2026, enviado a
  Physics Reports. "Across domains, the evidence is strongest for local
  triadic stability and weakest for system-wide balance"; fuera de lo social
  la relevancia "remains less settled". Problemas abiertos (sec. 6.1) no
  leídos [verificar].

Uso: respalda el nulo SCM-FT, el reporte de potencia y la categoría
"indeterminado"; calza con que genética y regulación no tengan clivaje.

## 2. Comparación entre dominios: competidor más cercano

- Zhang, Boichak, Alexander, Peixoto, Altmann. *Mesoscale structures in
  signed networks*. Aceptado en Science Advances (2026),
  [doi:10.1126/sciadv.aee5886](https://www.science.org/doi/10.1126/sciadv.aee5886),
  [arXiv:2512.11281](https://arxiv.org/abs/2512.11281).
  SBM con signo (bayesiano, corregido por grado); clasifica pares de bloques
  en 18 tipos. 24 redes: 18 sociopolíticas, 2 financieras (Bitcoin OTC,
  Alpha), 4 de regulación génica; varias son nuestras (New Guinea, Monastery,
  CoW, Congreso). Las estructuras desbalanceadas a mesoescala son comunes aun
  con mucho balance en triángulos. Louvain y vidrio de espín devuelven
  particiones balanceadas que se pueden "wrongly interpret" como
  confirmación del balance. Lista exacta de redes y resultados por dominio
  [verificar, Tabla S2].

Diferencia con nosotros: no prueban alineación, persistencia ni anclaje, no
miden potencia del nulo y no incluyen redes de correlación. Su advertencia
sobre los detectores es la misma lógica del nulo de Cl1 (mismo detector con
signos permutados).

## 3. Polarización como antagonismo por alineación

- Fraxanet, Pellert, Schweighofer, Gómez, Garcia. *Unpacking polarization:
  Antagonism and alignment in signed networks of online interaction*. PNAS
  Nexus 3(12), pgae276 (2024).
  [PMC11655294](https://pmc.ncbi.nlm.nih.gov/articles/PMC11655294/).
  Polarización = antagonismo × alineación; datos Birdwatch y DerStandard.
  Dicen que "cleavage" está "overexpanded". Definiciones exactas [verificar].

Uso: citar y distinguir de Cl1 y Cl2 (su alineación es global; la nuestra es
por tema, con el eje estimado sin las aristas del tema).

## 4. Redes de correlación y quitar el modo global

- Dahake, Chakraborty. *Sectoral inter-dependencies drive the loss of
  structural balance in signed financial networks*.
  [arXiv:2608.12023](https://arxiv.org/abs/2608.12023), ago 2026.
  S&P 500 2010–2024, ventanas de 252 días; quitan el modo de mercado y el
  ruido con matrices aleatorias, luego asignan signo por umbral. Nulos de
  recableado de signos y STP; "structural imbalance arises predominantly from
  interactions between sectors". Umbral z > 3 y detalle de nulos [verificar].
  Nuestro resultado en FF49 indica que quitar el modo de mercado ya produce
  clivaje; posible caso del mismo artefacto, a confirmar leyendo sus métodos.
- Murphy et al. *The impact of global signal regression on resting state
  correlations: Are anti-correlated networks introduced?* NeuroImage (2009).
  [PMC2750906](https://pmc.ncbi.nlm.nih.gov/articles/PMC2750906/).
  La regresión de la señal global obliga a que haya correlaciones negativas.
- Fox, Zhang, Snyder, Raichle. *The global signal and observed anticorrelated
  resting state brain networks*. J Neurophysiol 101, 3270–3283 (2009).
  [enlace](https://journals.physiology.org/doi/full/10.1152/jn.90777.2008).
  Sostienen que parte de las anticorrelaciones es biológica.

Uso: nuestro HCP reproduce el lado de Murphy; lo nuevo es el nulo de factores
no negativos y mostrar el mismo artefacto en finanzas, cerebro y clima.

## 5. Tiempo

- Shang, Zhang, Tang. *Inference for Balance in Dynamic Signed Networks*.
  [arXiv:2606.08786](https://arxiv.org/abs/2606.08786), jun 2026.
  Inferencia del momento triangular con suavizado temporal; datos ICEWS.
  Mide balance en el tiempo, no persistencia de un eje: referencia para Cl3.

## 6. Revisión general y problemas abiertos

- Diaz-Diaz, Candellone, Gonzalez-Casado, Fraxanet, Vendeville, Ferri,
  Teixeira. *Signed Networks: theory, methods, and applications*.
  [arXiv:2511.17247](https://arxiv.org/abs/2511.17247), v4 ago 2026.
  Problemas abiertos (títulos de la sec. 8): "Defining and measuring
  polarisation", "Systematic evaluation across datasets and domains", "Moving
  beyond balance as the dominant lens". Advierte que un atributo de nodo usado
  para inferir los signos no sirve para validarlos: aplica a Cl4 en Travian
  (alianzas).
- Candellone et al. *Negative ties highlight hidden extremes in social media
  polarization*. Network Science 13, e10 (2025).
  [pdf](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/0C314CE8BF4A5F875A6612B6D77DA2D5/S2050124225100064a.pdf/negative_ties_highlight_hidden_extremes_in_social_media_polarization.pdf).

## 7. La conferencia COMPLEX NETWORKS (CNA)

Revisado el 2026-12-16 en [complexnetworks.org](https://complexnetworks.org/).
CNA 2026 fue en Granada, 2–4 dic 2026. El número especial (PLOS Complex
Systems y otras cinco revistas) notifica invitaciones el 14 dic 2026 y cierra
el 19 mar 2027 ([special-issue](https://complexnetworks.org/special-issue/)).

Premios. La conferencia no da premio al mejor paper; premia presentaciones
(oral, lightning, póster) y sostenibilidad. 2026 sin publicar.

| Año | Premio | Trabajo |
|---|---|---|
| [2025](https://2025.complexnetworks.org/awards/) | Oral / Lightning / Póster | Carolina Shaul / Jenifer Nguyen / Zhouming Wu (sin títulos en la página) |
| [2024](https://2024.complexnetworks.org/awards/) | Oral | Failla, *Y Social: a LLM-powered Social Media Digital Twin* |
| 2024 | Lightning | Agrawal, *Predicting Interactions in the Weapons of Mass Destruction Knowledge Graphs* |
| 2024 | Póster | Cau, *Bots of a Feather: Mixing Biases in LLMs' Opinion Dynamics* |
| [2023](https://2023.complexnetworks.org/awards/) | Oral | Tabachová, Diem, Borsos, Thurner, *Supply chain adjusted exposure of banks to climate policy relevant economic sectors* |
| 2023 | Lightning | Antelmi, La Cava, Pera, *Finding Hidden Swingers in the 2022 Italian Elections Twitter Discourse* |
| 2023 | Póster | Ferreira-Saraiva, Carvalho, Pita, *Explicit replies as coordination mechanisms in online group conversations* |

Trabajos afines en el [programa 2025](https://2025.complexnetworks.org/program/)
(solo títulos, sin leer):

- *Discovery of Locally Closed Communities in Directed Signed Graphs* (Ranashing, Bhatnagar).
- *Signed network models for portfolio optimization* (Adhikari).
- *Effects of Mention Targeting Bias on Information Cascades in Signed Networks* (Hirakura).
- *Nationalization of Partisan Interactions and Mass Polarization* (Li).
- *Brokers in Polarizing Opinion Divides* (Fan).
- *Stable Boundaries of Opinion Dynamics in Heterogeneous Spatial Complex Networks* (Bierwirth, Lengler).

Ninguno trata balance estructural ni clivaje entre dominios. El programa 2026
carga por JavaScript y el libro de resúmenes
([zenodo 24605971](https://zenodo.org/records/24605971), PDF de 104 MB) no se
revisó.

Lectura: lo premiado y frecuente en CNA es redes sociales en línea, LLM y
dinámica de opiniones; las redes con signo aparecen como métodos (comunidades,
portafolios, cascadas), no como pregunta comparativa. El paper llega a un
nicho poco ocupado en la propia conferencia.

## Posicionamiento

| Ya existe | Lo nuestro |
|---|---|
| Nulos con signo; la conclusión depende del nulo | Potencia del nulo medida y categoría "indeterminado" |
| Polarización = antagonismo × alineación | Clivaje DF4 con cuatro cláusulas, cada una con su nulo |
| Mesoescala en 24 redes | Comparación entre dominios con la política como control |
| Debate GSR en cerebro | Artefacto de quitar el modo global en finanzas, cerebro y clima |

Nota: el repo de la tesis (`bpalas/signed-cleavage-chile`) es público y los
buscadores lo indexan con la definición DF4. Considerarlo por prioridad y por
revisión doble ciego.

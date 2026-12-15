# Prevalencia del eje en 30 redes de Netzschleuder (2026-12-15)

Corpus: 22 colecciones signadas de Netzschleuder (`scripts/fetch_netzschleuder.py`,
licencias de cada fuente original `[verificar]`), convertidas con
`python/signed_roles/builders/netzschleuder.py` según `configs/netzschleuder.yaml`.
Diagnóstico con `julia/null_freedom.jl` y `julia/axis_count.jl` (nulo SCM-FT,
50 muestras, umbral de efecto 1,05). Resultados en
`results/2026-12-15-prevalence/` (no versionado).

## Decisiones de construcción

- Signo: el de la columna de la colección. Empates y valores 0 se descartan.
- Aristas dirigidas o repetidas: se suman los signos por par; los pares que se
  cancelan se descartan (`symmetrization: sum`).
- `us-senate-rollcall`: la fuente da la fracción de votaciones en que dos
  senadores coinciden. Se firma + si coinciden en más de la mitad y − si en
  menos. Es una decisión nuestra; trae el partido de cada senador
  (`party_code`), aún no usado.
- `us-senate-cosponsorship`: la mayoría de los nombres vienen vacíos; cada
  Congreso es una red aparte y no se puede seguir a un senador entre Congresos.
- Excluidas: `un_votes` (bipartita, requiere proyección), `wiki_link_dyn` (el
  signo es creación o borrado de enlace), grafos de Fedivertex sin signo,
  semanas de Newcomb sin signo (solo la 15 está firmada).

## Clases

- **indeterminada**: menos de 40 % de aristas libres en el nulo.
- **eje**: al menos un eje sobre el nulo con el umbral de efecto.
- **sin eje**: más de 80 % de aristas libres y ningún eje (negativo informativo).
- **sin eje (potencia baja)**: 40–80 % de aristas libres y ningún eje.

Redes temporales: una clase por periodo.

## Resultados

| Dominio | Red | n | Aristas | Libres | Ejes | λ₁ / nulo | Clase |
|---|---|---|---|---|---|---|---|
| Política | Senado EE.UU., votaciones (110 Congresos) | 93 | 4.166 | 0,99 | 2 (0–4) | 1,67 | eje en 87 de 110 |
| Política | Senado EE.UU., copatrocinio (22 Congresos) | 101 | 2.442 | 0,87 | 2 (1–4) | 1,76 | eje en 22 de 22 |
| Política | Partidos eslovenos | 10 | 45 | 1,00 | 1 | 1,82 | eje |
| Política | Menciones en debates (ConVote) | 219 | 521 | 0,53 | 4 | 1,20 | eje |
| Grupos chicos | Tribus de Nueva Guinea | 16 | 58 | 0,88 | 2 | 1,44 | eje |
| Grupos chicos | Monasterio de Sampson (5 tiempos) | 18 | 77 | 0,92 | 2 (0–2) | 1,24 | eje en 4 de 5 |
| Grupos chicos | Equipos de pilotos | 48 | 273 | 0,95 | 4 | 1,14 | eje |
| Grupos chicos | Eastern College | 17 | 36 | 0,75 | 0 | 1,07 | sin eje (potencia baja) |
| Grupos chicos | Newcomb, Collins (×2) | 17–776 | 40–770 | 0,00–0,01 | 0 | 1,00 | indeterminada |
| Biología | Correlaciones craneales (×3) | 44 | 946 | 0,95–1,00 | 0–3 | 1,00–1,12 | eje en 2 de 3 |
| Biología | OmniPath | 40.683 | 830.463 | 0,88 | 0 | 1,00 | sin eje |
| Biología | TRRUST humano y ratón | 1.850–2.057 | 3.900–4.586 | 0,44–0,50 | 0 | 1,01–1,03 | sin eje (potencia baja) |
| Competencia | Ajedrez | 6.822 | 32.650 | 0,89 | 0 | 0,97 | inválida (ver cautelas) |
| Competencia | Ligas de fútbol (×4) | 16–20 | 84–114 | 0,82–1,00 | 0 | 0,82–0,94 | inválida (ver cautelas) |
| Social en línea | Wikipedia, elecciones | 7.115 | 100.355 | 0,80 | 0 | 1,02 | sin eje |
| Social en línea | Slashdot (×2), Epinions, Reddit, Wikipedia usuarios | 67.000–139.000 | 0,3–0,7 M | 0,41–0,67 | 0 | 1,01–1,05 | sin eje (potencia baja) |
| Social en línea | Wikipedia, conflictos de edición | 115.822 | 2,0 M | 0,32 | 0 | 1,00 | indeterminada |
| Social en línea | Lemmy, bloqueos (15 meses) | 366 | 52.143 | 0,01 | 0 | 1,00 | indeterminada (0,1 % negativas) |

## Lectura

1. **La política tiene eje en las cuatro redes**, y en las series del Senado
   en casi todos los Congresos (87 de 110 por votaciones, 22 de 22 por
   copatrocinio), con λ₁ 1,7 veces el nulo. Es el control positivo que se
   esperaba.
2. **Fuera de la política, el eje aparece en dos tipos de red:**
   - **Grupos chicos con facciones** (tribus, monasterio, pilotos): los casos
     clásicos de la teoría del balance. Son redes de 16–48 nodos.
   - **Redes de correlación** (medidas craneales). En FF49 el eje resultó ser
     un artefacto de quitar el modo de mercado (`docs/correlation-null.md`).
3. **No aparece en redes sociales en línea ni de regulación génica.** En
   OmniPath el negativo es informativo: el test tiene potencia y el eje no
   supera al nulo. En las redes sociales en línea la potencia
   es baja o nula, así que la ausencia es débil; lo observado (exceso de
   1–5 %) coincide con Bitcoin y Wikipedia RfA.
4. **Titular provisorio.** El eje de clivaje no es una propiedad genérica de
   las redes signadas. Aparece donde las relaciones expresan pertenencia a
   grupos (política, facciones) o factores comunes (correlaciones), y
   desaparece en confianza en línea y regulación una vez
   descontados los grados con signo.

## Cautelas

- **Competencia inválida.** "A le ganó a B" es antisimétrico: para B es una
  derrota. Colapsado a arista no dirigida, el signo depende de quién era
  local o jugaba con blancas, no de una relación entre el par. Ajedrez y
  fútbol quedan fuera hasta definir otra regla.
- "Eje" no es aún "clivaje": faltan los criterios de núcleo y persistencia.
- En las redes de correlación, el eje puede reflejar cómo se construye la red
  (correlaciones de medidas con un factor de tamaño común, o el modo de
  mercado removido en FF49). Hay que comprobarlo antes de llamarlo clivaje.
- El signo del Senado por votaciones depende del umbral de 0,5.
- Varias redes de grupos chicos tienen menos de 50 nodos; el resultado se
  sostiene por su λ₁ / nulo alto, no por su tamaño.
- De las seis redes sociales en línea sin eje, solo Wikipedia elecciones tiene
  potencia alta; en las otras cinco la ausencia es débil.

## Siguiente

- Validar con `party_code` que los lados del eje del Senado son los partidos.
- Criterios de núcleo y persistencia por red.
- Revisar el eje de las correlaciones craneales (¿factor de tamaño?).

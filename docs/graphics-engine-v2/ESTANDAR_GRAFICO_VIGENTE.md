# Estándar gráfico vigente para vídeos 3D de baloncesto E2A

**Norma permanente del propietario (brief "Next generation 3D reel production", 25 dic 2026):** todo vídeo 3D de baloncesto
nuevo se hace con la generación gráfica **más reciente que sea estable y visualmente superior**, no simplemente la última
rama. Se conservan las mejoras anteriores y los sistemas viejos quedan como respaldo (no se borran). No se tocan másteres
aprobados de E2A Learn sin autorización.

## 1. Generación vigente (25 dic 2026)
| | |
|---|---|
| Motor | **E2A Graphics Engine gev2, versión V3** (look `v3`) |
| Código | rama `claude/project-thread-b1vo7c` (línea V2.1 → V3) y ramas que la contienen (p. ej. `claude/project-thread-ipzwiq`, reel Off-Ball Curl) |
| Respaldo estable | V2.1, etiqueta `gev2-v2.1` (commit `b48dbcb`) |
| Por qué V3 | En producción real: reel 2-3 poste alto V002 **publicado** 25 dic (IG+TikTok) y su trial; Zone Offense V002 y remakes de Learn sobre V3 congelado. Banco de medidas (`V3_STATE.md`): pie plantado 2,52 → 0,40 cm, cuerpos solapados 21 → 2, dedos dentro del balón ≈130 → 0–1 fotogramas. Jurado a ciegas 27/30 a favor de V3 |
| Encendido por defecto en V3 | piernas plant/legroom/swingfold, catch ride y dedos fuera del balón, muñecas de mate/bandeja, caras (dientes, labios, mirada, piel), suelo/canasta V3 |
| Apagado (opcional, suspendió la prueba a 360 px) | `whiteFolds`, `RELIEF` (músculo), `--tier ULTRA_ADAPT`, `GEV2_ARMSWING=1` |

Comprobado de nuevo el 26 dic 2026 (reel Lituania, brief "The art of creating an advantage"): ninguna rama posterior trae una
generación más nueva y validada (las ramas `*-gev3` son remakes de Learn sobre este mismo V3 congelado). Sigue vigente gev2 V3.

Comprobado otra vez el 26 dic 2026 por la tarde (brief "Defensive Transition & Full Court Press Break", que pide usar el
motor más nuevo y estable): la última rama de código gráfico es la línea V3 (`wuofc6` → `v8sq17`); no hay generación posterior
validada. Decisión: Defensive Transition V001 se hace en gev2 V3 (`--look v3`, plancha ULTRA + `overlay.sh`).

Lo que se nota en el móvil (lección V3): suelo, finalizaciones con inercia, manos en las recepciones, caras en primeros
planos. El detalle de shader (pliegues, músculo) no se ve cuando los jugadores ocupan 8–25 % de la altura: no gastar render en eso.

## 2. Pipeline recomendado (un reel 9:16)
1. **Jugada**: escenario JSON → `python3 tools/gev2/tactics/scenario.py <escenario>` (defensa reactiva, bloqueos legales,
   `expects` que fallan si la jugada no es la pedida) → `tools/gev2/tactics/intel.py` → `tools/gev2/bodies.py <play> --out DIR`
   (necesita `scipy`). Validar: 0 errores de balón, 0 cuerpos solapados, lint de estados revisado.
2. **Voz**: una toma Nathaniel continua (regla 8 de CLAUDE.md) + palabras con tiempos.
3. **Montaje**: generador de formato (`tools/gev2/pieces/<formato>.py` + historia JSON) → `upgrade.py --look v3`.
4. **Sonido**: `<formato>_audio.py` (voice-dynamics `--preserve`, música licenciada 14–20 dB bajo la voz, SFX de la librería
   E2A) → `tools/audio/e2a_audio_gate.py` PASS + escucha humana.
5. **Títulos**: `tools/gev2/pieces/placement.py edit.json placed.json --report r.json` (ver §3).
6. **Bundle**: `cd template && GEV2_ATHLETES=/none GEV2_ANIM=DIR GEV2_SEQ=/none bash scripts/gev2-bundle.sh BUNDLE`.
7. **Prueba**: `node scripts/gev2-export.mjs placed.json prev.mp4 --preset reel --profile PREVIEW --serve BUNDLE --frames F`
   (≈10 min; el lint de EDIT.md se ejecuta primero y un FAIL para el render).
8. **Final en dos pasadas**: plancha 3D sin capas (`"layers": []`, `--profile ULTRA` o `PRODUCTION`) y luego
   `tools/gev2/pieces/overlay.sh placed.json BUNDLE plancha_frames out.mp4 mix.wav` (cambiar un título = ~3 min, sin redibujar el 3D).
9. **QC**: `tools/gev2/qc/run.py`, `scripts/qc-video.py`, sonoridad −14 LUFS ±1 / TP ≤ −1, STT real de los últimos 10 s, fotogramas a tamaño móvil.

Formatos listos: `highpost.py` (una recepción, tres lecturas; `kit/POSTE_ALTO.md`), `reads.py` / `make_reel.py` (una acción,
varias respuestas; `kit/LECTURAS.md`), `coaching_lab.py`, **`offball.py` (acción sin balón: corte + bloqueo + curl; `kit/OFFBALL.md`)**, **`screenthreat.py` (el bloqueador se convierte en la amenaza: bloqueo indirecto + doble corte; `kit/SCREENER_THREAT.md`)**, **`transition.py` (defensa en transición a toda pista: error, primera persona, rebobinado, reglas, 3v2, falta disruptiva, repetición; capas nuevas en `template/src/gev2/edit/transition.tsx`; `kit/TRANSITION_DEFENSE.md`)**.
Todo formato nuevo de vídeo 3D se construye sobre esta generación (o una posterior validada según §5); los formatos antiguos no se reutilizan por comodidad.

## 3. Tipografía (norma permanente, 25 dic 2026)
Los títulos **nunca** tapan jugadores, balón, aro/tablero, trayectorias ni posiciones defensivas, y respetan las zonas
seguras de IG/TikTok. `placement.py` mira cada fotograma del título y prueba, en este orden: más pequeño → más compacto →
otro sitio libre → menos tiempo → etiqueta corta → quitarlo (y lo dice en el informe). Máximo dos gráficos a la vez
(el lint lo hace cumplir; las etiquetas de rol se encadenan con la voz, no se muestran cuatro a la vez).

## 4. Obsoleto para vídeos NUEVOS (se conserva como respaldo, no se borra)
| Sistema | Estado |
|---|---|
| Tactical3D/Remotion "legacy" (`template/src/t3d`, episodios `template/tactical/episodes/_gen-*.py`) con atletas v33, Realism V2 → V3.3, Motion Engine V4 | [HISTORIC] para 3D nuevo; sigue sirviendo para re-ediciones de vídeos ya hechos con él |
| Look HORNS V2 / Visual Standard v1 (`e2a-visual-standard-v1.json`) como **aspecto 3D** | sustituido por gev2 V3; sus reglas editoriales (máx. 2 overlays, una idea cada vez, sin silencios > 2,9 s) siguen vigentes |
| Jugador MPFB por defecto (`lab-mpfb-default-player`), laboratorios Blender | [HISTORIC] |
| gev2 V2.1 | respaldo estable (`gev2-v2.1`), no se usa salvo fallo de V3 |
| Remakes de E2A Learn | siguen en el puente V3 congelado; **no re-renderizar másteres aprobados sin autorización** |

## 5. Cómo se cambia de generación en el futuro
Una generación nueva pasa a ser la vigente solo si: (1) pasa sus tests y el banco `tools/gev2/bench_v3.py` sin empeorar lo
medido, (2) hay al menos un vídeo entregado con ella y revisado (idealmente aprobado o publicado), (3) gana a tamaño de
móvil (jurado a ciegas o prueba de 360 px), (4) conserva las mejoras de la anterior. Entonces se actualiza esta página,
la regla 14 de `CLAUDE.md` y la memoria del proyecto.

- 2026-12-26 (brief del propietario "Defensive transition & full court press break"): confirmado de nuevo que **gev2 V3 es el estándar de producción 3D** para todo vídeo nuevo. E2A_FULL_COURT_PRESS_BREAK_V001 se hizo con él y añadió el kit opcional de presión a toda pista (`kit/PRESSBREAK.md`), que no pasa a ser estándar hasta que el propietario lo apruebe.

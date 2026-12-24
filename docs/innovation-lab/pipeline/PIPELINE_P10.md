# Pipeline P10: idea → CANDIDATO de publicación (Innovation Lab S2, ola 3, equipo E, rama `lab/pipeline10`)

Estado: **PROTOTIPO FUNCIONAL**, probado de punta a punta (12 tests, 3 ejecuciones reales, 1 render real). **Nunca publica, nunca programa,
nunca llama a Metricool ni a ElevenLabs.** La voz solo se estima (caracteres / créditos). El resultado es un *candidato* con todo
lo que falta para que una persona lo apruebe.

## Uso

```bash
python3 -I tools/lab/pipeline/run.py --idea "<frase de entrenador | id de situación | play:ID[,ID..]>" \
    --format iq|wrongright|three|mind|detail|euro|reel --out DIR [--render] [--resume] [--until STAGE] \
    [--style tactical_authority|curiosity_suspense|documentary_storytelling|high_energy_social|educational_clarity] \
    [--waive 'CHECK=motivo'] [--fix-screens]
python3 -I tools/lab/pipeline/run.py compare DIR/v001 DIR/v002 [--md out.md]   # diferencias de estados, hashes y puntuaciones
python3 -I tools/lab/pipeline/run.py status DIR                                  # una línea por versión
python3 -m pytest -q tools/tests/test_lab_pipeline.py                            # 12 tests (~20 s, 2 de ellos e2e reales)
```
Códigos de salida: 0 = candidato (ninguna etapa FALLIDA), 1 = una etapa falló, 2 = uso incorrecto.

## Etapas (cada una reutiliza una herramienta que ya existía)

| # | etapa | qué ejecuta | se detiene si |
|---|---|---|---|
| 1 | idea | `situations.json` (id = nombre en slug: `drop`, `low-man`, `spain-pnr`…), ids de jugada, o frase libre | la idea no sirve para el formato (p. ej. `wrongright` sin pareja mal/bien; `reel` sin tablero) |
| 2 | play | jugadas canónicas **copiadas** (nunca se escriben) o `text2play.text_to_board` (+ `branches.derive` drop/switch/blitz para `three`) → `board_to_play.convert` (esquema, compilación, estructura) | error de parseo, esquema, compilación o estructura |
| 3 | gates | por jugada: estructura, `human_limits`, `test-play.mts`, `run_ball_suite.py`, `ball_state` V2, `lint_play.py` (límites de `feasible.py`), `qc2 --no-skeleton`; `states.py` como aviso; `--fix-screens` = `screen_set_fix.py` (copias `-ss` locales) | cualquier hallazgo bloqueante no dispensado |
| 4 | script | líneas editoriales (gancho, setup, pregunta, lección) + borrador de narración → `narration_styles.direct_style` (estilo por formato) → prompt de una toma Nathaniel comprobado con `narrator.py`; **estimación de voz** (caracteres, créditos SUPUESTO 1/carácter) y coste `cost_estimator.py` | el prompt no cumple el estándar Nathaniel / `narrator.py` |
| 5 | edit | `build_format.py` (iq / wrongright / three → props FormatReel + `check_rules`), `build_format2.py` (mind / detail / euro → facts + plan + `check_plan`), `pb2v.py` sin render (reel: lecturas, cut planner, fábrica) | regla del propietario incumplida o pb2v rc ≠ 0 |
| 6 | render | solo con `--render`: el render del propio builder bajo `/tmp/lab/render.lock`, concurrencia 2 | render sin MP4 |
| 7 | qc | `qc2.py --bb --visual-qa --audio-hook` (sobre el MP4 si existe; si no, solo datos) + `video_score.py` | ERROR real de qc2 (los NO aplicables al formato se reclasifican EXPECTED con su motivo documentado) |
| 8 | package | **siempre**: `manifest.json`, `README.md` (ENTREGA en español), `CHECKLIST_HUMANO.md`, copia de guion, prompt, estimación, SRT, plan, informes y MP4 | — |

Registro por etapa (`DIR/vNNN/stages/<etapa>.json`): estado (PASS / WARN / SKIPPED / FAILED / NOT_RUN), motivo, huella de entradas,
salidas con sha256, resumen, tiempos y versión de cada herramienta usada (sha256 del archivo fuente + `git HEAD`).

- **Versionado**: cada ejecución crea `v001`, `v002`…; `--resume` continúa la última versión (si la idea/formato coinciden).
- **Idempotencia**: con `--resume` una etapa PASS/WARN/SKIPPED se salta si su huella (parámetros + hashes de las salidas anteriores +
  hashes de las herramientas) no cambió; todo lo posterior a una etapa re-ejecutada se re-ejecuta. Probado: cambiar solo `--render`
  re-ejecuta render + qc.
- **Fallo honesto**: la primera etapa FAILED detiene el resto (NOT_RUN), el paquete se escribe igual con «FAILED at <etapa>» y el motivo.
  Un fallo inesperado (excepción) es FAILED con el traceback, nunca PASS.
- **Dispensas** (`--waive 'CHECK=motivo'`): solo con motivo escrito (≥ 8 caracteres); quedan como WAIVED en gates/qc y aparecen en la
  checklist humana para que el entrenador o el propietario las confirmen.

## Ejecuciones reales (21 dic 2026, este contenedor compartido)

| idea | formato | resultado | tiempos |
|---|---|---|---|
| `drop` (situación) | three | **CANDIDATE (rendered)**: 3 jugadas lab-s2-pnr drop/switch/blitz, prefijo compartido 0.000 m, 23.2 s, 696 fotogramas, 1080x1920, sin audio; qc2 0 ERROR real (2 EXPECTED: FLOOR_BAD_FRAMES en tablero 2D, RT_AUDIO silencioso); video_score 64.8 / 85 de peso cubierto | gates 12 s, render 75 s (incl. espera del lock), qc 73 s; sin render ~13 s |
| frase del propietario («The player 3 has the ball up top… two possible offensive options appear») | reel | **FAILED at gates**: rama DROP, `QC2 BODY_YAW_RATE O4 8.4 s` (límite documentado de bbfix) | 8 s |
| `low-man` (situación) | iq | **FAILED at qc**: `bb_checks` THREE_SECONDS, O1 5.26 s en la zona restringida en `lab-s2-pnr-low-man-help` (no lo detectaba ningún gate anterior) | 10 s |

| frase del propietario (ownerfix, wave 4) | three `--render --turn-budget` | **CANDIDATE (rendered)**: drop/switch/blitz desde la frase, gates PASS (2 avisos), 23.2 s 1080x1920, qc2 0 ERROR real, video_score 66.8 / 85 | play 4 s, gates 6.5 s, render 43 s, qc 62 s |
| `low-man` (ownerfix) | iq `--until gates` | gates PASS con la nueva `lab-s2-pnr-low-man-help-out`; `play:lab-s2-pnr-low-man-help` ahora **FAILED at gates** (bb_checks THREE_SECONDS) | 3 s |

**ownerfix (S2 wave 4)**: la etapa gates ejecuta también `bb_checks.py` en CADA jugada (ERROR = bloqueante, HEURISTIC = aviso),
así el fallo de 3 segundos aparece antes del render. `--turn-budget` (opt-in) aplica `tools/lab/motion/turn_budget.py` a las copias
locales de las jugadas en la etapa play (como `pb2v --turn-budget`). El fallo de tiempo repetido de `branches.derive(blitz)` está corregido.

Determinismo comprobado: los MP4 de v002 y v003 de `drop/three` tienen el mismo sha256 (`compare` no marca el mp4 como cambiado).
Otros hallazgos de las pruebas (no corregidos aquí, no son archivos de este proyecto):
- `branches.derive(..., blitz)` sobre la frase del propietario genera una pista de X2 con tiempo repetido (5.597 → 5.597): falla en la etapa play con `format three`.
- Las jugadas de demo de los formatos (`lab-lm-wrong-v2`, `horns-rp-a-help`, `lab-lm-wrong`) **no pasan** los gates estándar (test-play: aceleraciones 37–70 m/s²; lint ACCEL): con este pipeline solo se puede usar con `--waive` explícito.

Paquetes en `SHOWROOM/S2/E_pipeline/` (carpeta privada): `01_PASS_drop_three_rendered/` (con MP4), `02_FAIL_owner_sentence_reel_gates/`,
`03_FAIL_lowman_iq_qc_three_seconds/`, `COMPARE_v001_v003.md`, `COMPARE_v002_v003.md`, `01_drop_three_contact_sheet.jpg`.

## Límites (honestos)

- Guion = plantillas deterministas por formato (borrador para revisión), no escritura creativa; las cifras del vídeo vienen de los builders.
- Créditos de voz = SUPUESTO 1 crédito/carácter; la cifra real hay que pedirla con `estimate_only` antes de generar (regla 8).
- `mind` / `detail` / `euro` y `reel` necesitan render 3D (caro): el pipeline lo soporta pero solo se probó el plan (`mind` con dispensa) y
  el render 2D (`three`). `wrongright` necesita una pareja mal/bien que pase los gates: hoy ninguna del catálogo lo hace.
- `video_score`: narration_mix sale 100 en un vídeo silencioso (no hay nada que penalizar): el paquete lo marca N/A.
- `stages.py` solo entra en la huella del paquete (si entrara en todas, cualquier edición re-renderizaría todo); los archivos de las
  herramientas reutilizadas sí entran en la huella de su etapa.
- qc2 con `--play` repite los chequeos de movimiento de los gates; las dispensas se aplican en ambos sitios.

## Archivos
`tools/lab/pipeline/run.py` (CLI, versiones, reanudación, compare/status), `stages.py` (las 8 etapas), `common.py` (constantes, StageFail,
hashes), `tools/tests/test_lab_pipeline.py`. Ningún archivo del motor, `Root.tsx`, jugada, default ni máster tocado.

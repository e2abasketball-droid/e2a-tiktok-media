# E2AL-002 · The 2-3 Zone Defense · V4 (auditoría 13-12-2026)

Base: V3 (`claude/project-thread-malgd2` @ d15e600, sha `cf0aa530…`). Misma toma de voz (empalme V3), 0 créditos.
Rama: `claude/project-thread-gg9yqq`. Las reglas comunes `00_SISTEMICOS.md` no estaban en los archivos del proyecto:
se aplicaron los SYS tal como los describe el brief de 002.

| # | Hallazgo | Corrección | Comprobación |
|---|---|---|---|
| 1 | P1 S-3SEC (O4 en la zona) | O4 espera en (-2,75, 6,0) (spot local `L_EL`; `SPOTS` compartido sin tocar). Recepción del poste alto en la línea de TL (y = 6,0): hp en (1,3, 6,0) (lado del balón de X1, que está en la línea), full en (-1,3, 6,0). hp_good: flash a (-0,95, 6,0) y vuelta a `L_EL`. full: tras el pase a la esquina corta, directo a (2,0, 6,3). X5 sube a y = 5,15 (validador: opt-in `x5StepUpMax` 5,3). Defensores de arriba "dig" por encima del balón; X1 en full cierra a (-4,3, 6,4) para no cruzar a O4 | `learn/tools/three_sec_audit.mts` (nuevo): racha máxima 2,11 s (V3: 9,07 s), 0 fallos → `restricted_area_dwell.json` |
| 2 | P2 S-HIGHPASS | Skip passes de rot y full: `fl=1.0, arc=3.0`. X4 `react -0.3` (sale cuando el pasador carga): llega corto y algo tarde (1,1 m al recibir, en posición 0,2 s después) | apex máx 3,03 m en todos los pases; validate 125/125, rules 70/70 |
| 3 | P2 V-OUTLET-OFFSCREEN | 06-outlet: cámara que se abre a `CAM_OUTLET` (pista hasta y = 14,2) en 0,8 s desde el corte (los que vuelven ya corren en el corte) | `tactical_framing.py` OK (X1, X3, balón) |
| 4 | P3 V-BALLFRAME | 06-box: sin push, 10 % más abierta y target +1,0 m. 07-m7-good: cámara de la región hasta y = 12 | stills 250,8 / 251,2 con el arco dentro; framing OK en 07-m7-good |
| 5 | P4 S-CONTRAST | sub rojo del caption "HIGH POST → SHORT CORNER" en `#FF8A80` (7,4:1 sobre navy; antes 4,3:1). `subColor` opt-in en E2ALearn | cálculo WCAG |
| 5 | P4 S-PANEL | sub de "READ THE SHOT" acortado: "long misses come off the weak side" | — |
| 5 | P4 S-READ | "2 AT THE TOP"; "THE MIDDLE SEES IT ALL / and talks"; "BALL PRESSURE"; "HIGH POST → SHORT CORNER" se mantiene hasta el final del plano (8,2 s) | ≤ 2,3 palabras/s |
| 5 | P4 S-SRT | `srt.py`: cada cue cabe siempre en 2 × 42 caracteres | 0 líneas > 42 |
| 5 | P4 V-CATCHSNAP | No era la recepción: al congelarse un clip justo en t = duración no hay hold activo y el balón v33 caía al balón del motor, a 0,7 m de las manos. El remap del montaje se queda 4 ms antes del final (7 planos). Sin cambios en el motor | ballV33 continuo; render de 12 fotogramas en 04:58 sin salto |
| 5 | P4 V-FLICKER | `bridge_cuts()`: un overlay igual a ambos lados de un corte (misma jugada) se emite como un solo tramo (sin fundido en el corte); badge "SLOW MOTION · ROTATION" único de 01:30 a 02:18 | props |
| 5 | P4 V-LABEL-COVER | 08-replay: STEPS UP elevado 0,75 m (z 3,0); RECOVERS bajo los pies (z 0, dy 70), fuera del soporte; nunca dos etiquetas de X5 a la vez | stills 363,2 / 371 |

Además: `playkit.dribble(hand=)` y la espera del reboteador en `rebound()` (V2, 9e4e01b) se habían perdido en el merge
87d18020; restaurados (aditivos). Sin ellos `plays.py` no corría.

QC de jugadas V4: validate 125/125 · rules 70/70 · ball contact 0 CONTACT/INTERCEPT (6 NEAR) · ballhandling 0 ·
3 s 0 fallos · apex ≤ 3,4 m.

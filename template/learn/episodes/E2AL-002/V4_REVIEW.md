# E2AL-002 · The 2-3 Zone Defense · V4 (auditoría 13-12-2026)

Base: V3 (`claude/project-thread-malgd2` @ d15e600, sha `cf0aa530…`). Misma toma de voz (empalme V3), 0 créditos.
Rama: `claude/project-thread-gg9yqq`. Primera pasada según el brief de 002; segunda pasada (commit 97d5818c) alineada con
`00_SISTEMICOS.md` v1 (13-12), recibido después (tabla SYS al final).

| # | Hallazgo | Corrección | Comprobación |
|---|---|---|---|
| 1 | P1 S-3SEC (O4 en la zona) | O4 espera en (-2,75, 6,0) (spot local `L_EL`; `SPOTS` compartido sin tocar). Recepción del poste alto en la línea de TL (y = 6,0): hp en (1,3, 6,0) (lado del balón de X1, que está en la línea), full en (-1,3, 6,0). hp_good: flash a (-0,95, 6,0) y vuelta a `L_EL`. full: tras el pase a la esquina corta, directo a (2,0, 6,3). X5 sube a y = 5,15 (validador: opt-in `x5StepUpMax` 5,3). Defensores de arriba "dig" por encima del balón; X1 en full cierra a (-4,3, 6,4) para no cruzar a O4 | `learn/tools/three_sec_audit.mts` (nuevo): racha máxima 2,11 s (V3: 9,07 s), 0 fallos → `restricted_area_dwell.json` |
| 2 | P2 S-HIGHPASS | Skip passes de rot y full: `arc=3.4` y vuelo limitado por SYS-2 a 0,968 s; outlet `arc=3.4` (0,968 s). X4 `react -0.3` (sale cuando el pasador carga): llega corto y algo tarde (1,1 m al recibir, en posición 0,2 s después) | apex balístico V3.3 ≤ 3,40 m en todos los pases (check 'pass apex' de validate.py) |
| 3 | P2 V-OUTLET-OFFSCREEN | 06-outlet: cámara que se abre a `CAM_OUTLET` (pista hasta y = 14,2) en 0,8 s desde el corte (los que vuelven ya corren en el corte) | `tactical_framing.py` OK (X1, X3, balón) |
| 4 | P3 V-BALLFRAME | 06-box: sin push, 10 % más abierta y target +1,0 m. 07-m7-good: cámara de la región hasta y = 12 | stills 250,8 / 251,2 con el arco dentro; framing OK en 07-m7-good |
| 5 | P4 S-CONTRAST | SYS-5 (decisión del propietario): sublínea del caption en negrita 700 con el mismo rojo `#E5483A` (texto grande, umbral 3:1). Se retiró el `subColor` de la primera pasada | still 02:48 |
| 5 | P4 S-PANEL | sub de "READ THE SHOT" acortado: "long misses come off the weak side" | — |
| 5 | P4 S-READ | "2 AT THE TOP"; "THE MIDDLE SEES IT ALL / and talks"; "BALL PRESSURE"; "HIGH POST → SHORT CORNER" se mantiene hasta el final del plano (8,2 s) | ≤ 2,3 palabras/s |
| 5 | P4 S-SRT | `srt.py`: 2 × 42 caracteres, cues de 1,0 a 7,0 s (SYS-6) | 95 cues, línea máx. 41, 1,0–6,75 s |
| 5 | P4 V-CATCHSNAP | No era la recepción: al congelarse un clip justo en t = duración no hay hold activo y el balón v33 caía al balón del motor, a 0,7 m de las manos. El remap del montaje se queda 4 ms antes del final (7 planos). Sin cambios en el motor | ballV33 continuo; render de 12 fotogramas en 04:58 sin salto |
| 5 | P4 V-FLICKER | `bridge_cuts()`: un overlay igual a ambos lados de un corte (misma jugada) se emite como un solo tramo (sin fundido en el corte); badge "SLOW MOTION · ROTATION" único de 01:30 a 02:18 | props |
| 5 | P4 V-LABEL-COVER | 08-replay: STEPS UP elevado 0,75 m (z 3,0); RECOVERS bajo los pies (z 0, dy 70), fuera del soporte; nunca dos etiquetas de X5 a la vez | stills 363,2 / 371 |

Además: `playkit.dribble(hand=)` y la espera del reboteador en `rebound()` (V2, 9e4e01b) se habían perdido en el merge
87d18020; restaurados (aditivos). Sin ellos `plays.py` no corría.

## Alineación con 00_SISTEMICOS.md (segunda pasada)

| SYS | Qué se hizo en esta rama |
|---|---|
| SYS-1 | Check 'three seconds (FIBA art. 26, ≤ 2,8 s)' en `validate.py` check_play (|x| ≤ 2,60, y ≤ 5,95; cuenta solo con control del ataque, pausa en el gesto de tiro, se corta en tiro/robo/rebote defensivo). Baseline de todas las jugadas en `learn/qc/three_seconds_baseline.json` (1.248 jugadas, 384 fallan en otros episodios; las 5 de 002 que fallaban en V3 están en verde). `SPOTS` HIGH_POST (0, 6,05), codos (±2,75, 6,0) en playkit (002 no los usa; la tabla de zona no se tocó). 002: máx. 2,24 s |
| SYS-2 | Tope de vuelo en `Play.pass_` (`pass_apex_cap` / `pass_t_max`, también para `fl` explícito y FCPlay a 4,0 m) y en los lobs de `clear_lanes`. Check 'pass apex (V3.3 ballistic)' en validate.py. `three_sec_audit.mts` mide ahora el apex balístico de V3.3 |
| SYS-3 | Punto 3 (etiquetas del 08-replay) hecho en la primera pasada. Puntos 1–2 (caption arriba + comprobación de proyección) no aplicados: ver la nota de la entrega |
| SYS-4 | Caption a `bottom: 112` (leyenda sin tocar), elección común del proyecto |
| SYS-5 | Sublínea `700 22px`, mismo color |
| SYS-6 | `srt.py` (arriba) |
| SYS-7 | `read_time()` en el generador: alarga el 'to' hasta el siguiente item del mismo tipo; textos acortados: "2 LOW DEFENDERS / each side of the lane", "HELP BEHIND". 0 rótulos por debajo de palabras/3,3 + 0,6 s |
| SYS-9 | Outlet: primera pasada (fila 3) |
| SYS-10 | 0 grafías británicas en textos de 002 (solo un comentario de código en E2ALearn.tsx, corregido) |
| SYS-11 | 002 no cita otros vídeos |

test-play.mts: ningún fallo nuevo frente a V3. Los que quedan ya estaban en V3 y son checks genéricos de defensa individual
("every defender guards an existing attacker", "lane open" a 1 m) más el tirón de O5 en c5-bad (22,7 m/s², igual que V3).
Un tirón nuevo de O4/X5 en hp (24,7 m/s²) se corrigió: trayectoria del flash suavizada y X5 react 0,14.

QC de jugadas V4: validate 149/149 · rules 70/70 · ball contact 0 CONTACT/INTERCEPT (6 NEAR) · ballhandling 0 ·
3 s máx. 2,24 s · apex ≤ 3,40 m.

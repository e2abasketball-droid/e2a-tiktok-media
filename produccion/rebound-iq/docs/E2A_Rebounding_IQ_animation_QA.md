# Animation QA (v1). Only checks that were actually run are listed.

## Motion (data, no render)
| Check | Tool | Result |
|---|---|---|
| Rebound physics + catch + legal seal, READY | tools/motion/rebound_audit.py | **20/20 PASS**: shot 8.1 m/s at 41°, apex 4.28 m, entry 36°; ring restitution e_n 0.76, tangential retention 0.29; catch at the jump apex, palms 0 inside the ball before the catch; airtime 0.617 s, rise 0.515 m; seal min pelvis distance 0.599 m, closest hand to the opponent's trunk 0.597 m (no push / no hold) |
| Same, LATE (O9 catches) | rebound_audit.py | **17/17 PASS** (airtime 0.617 s, rise 0.495 m) |
| Feet, pops, joints, READY | tools/motion/motion_validate.py | 1 defect: X2 elbow 164° at t = 0 (pre-existing default defence arms, X2 is background) |
| Same, LATE | motion_validate.py | 3: X2 elbow at t = 0, X7 toe slide 0.021 m over 0.73 s (below visibility at that framing), O9 1-frame leg overreach |
| Solved bones, v33 | scripts/qc-realism-v33.mts (X7, O9, O2, X2) | READY 12 rows: X7 head/ankle accelerations 2.07-2.27 s (the burst from the still seal into the attack steps; that stretch plays at ~0.3x in the edit), elbow 155-157° in the box-out; foot slide max 1 mm, no ball-body contact. LATE 7 rows (elbow flex, ankle accelerations). |
| Engine episode QC | scripts/qc-tactical3d.mts | 32/34: FAIL "duration 30-40 s" (the brief asks for 40-50 s: 46.3 s), FAIL 3 frames O9 at the left edge in the seal camera move; glass max 2 % (WARN) |
| Frame fit, X7 + O9 | scripts/frame-fit.mts --bottom 1720 | hook: O9 enters frame in the first 0.9 s (crashing in, intended); seal/diff 3+3 frames at the edge; ball leaves the top during the seal close-up flight (intended, camera on the seal) |

## Jersey
qa/E2A_Rebound_JerseyMeshQA_sheet.png: front and back, 8 poses (stance, seal, turn, attack step, take-off, catch,
ball to chin, landing). Straps continuous in every pose; no detached strap, no gap at the armpit. Known: the back
"7" reads narrow (Anton glyph on the cylindrical UV), front is clear.

## Rendered video
See qc/ (qc-video, floor flicker, loudness) once rendered.

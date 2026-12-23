# Turn-in-place budget — no more snapped turns of standing players (Innovation Lab S2, motionfix, 2026-12-21)

Status: VALIDADO AUTOMÁTICAMENTE (geometry / qc2 gates); the look of the turns needs a human eye (one still + one chart in
`SHOWROOM/S2/C_motionfix/`). No engine file touched. New ids only.

```bash
python3 -I tools/lab/motion/turn_budget.py PLAY --measure                         # list the body-yaw events (engine dump, 60 Hz)
python3 -I tools/lab/motion/turn_budget.py PLAY... --out-dir DIR --validate [--palm] [--install [--install-mode no-regression]]
python3 -I tools/lab/playbook/pb2v.py board.json --out DIR --turn-budget         # opt-in in pb2v (default unchanged, byte-identical)
python3 -m pytest -q tools/tests/test_lab_turn_budget.py                          # 10 tests
```

## 1. Root cause (measured)
qc2 `BODY_YAW_RATE` reads the dump's heading = `rig.ts simulate()` (bodyRowAt). That heading is a critically damped spring
(k = 26) toward a DESIRED facing. The desired facing **jumps in one frame** in three situations:

| situation | why the target jumps | measured |
|---|---|---|
| screener opens up after the screen (`lab-s2-zoom` O4, `hammer-b-rim(-ss)` O4 at 3.5 s) | the screen action's `face: X2` window ends (to + 0.1 s) -> play.ts facing (ball holder) | 172.5 deg, 1716 deg/s; 159 deg, 1593 deg/s |
| screener arrives and turns to his man (`hammer-b-rim-ss` O4 at 1.65 s) | the screen's `face` window starts (from - 0.1 s) while he already stands facing the ball (the -ss re-time made him arrive earlier) | 1693 deg/s |
| roller / any standing attacker at a shot (`lab-s2-wing-pnr-drop` O4 at 8.38 s) | play.ts: an attacker looks at the ball holder; while the ball is in the air there is no holder -> he looks at the basket | 153 deg (70 -> -135), 1528 deg/s |

A spring answering a step of D rad peaks at D·k/e rad/s (180 deg -> ~1720 deg/s): the sampler/rig never models turning in
place. Plays with `realism >= 2` clamp the spring at 12 rad/s (688 deg/s, still a qc2 HEURISTIC) and `motionV5` at 10 rad/s;
text2play plays and legacy plays have neither. So: **generator facing targets (step) + rig spring (no rate budget)**; the
sampler interpolation itself is fine.

## 2. Fix (generator side, `tools/lab/motion/turn_budget.py`, version turn_budget-1)
For every standing-player event that qc2 itself flags (same rule: > 1080 deg/s for >= 4 frames at 60 Hz) a **pivot ramp** of
explicit `face` actions (numeric angle, a type rig.ts and compile33 already support) turns the body on a minimum-jerk
profile with a PEAK of 540 deg/s (under qc2's 600 heuristic):
- placed in the lock-free window (never inside another face / roll action, body slower than 2 m/s);
- **pre-rotation**: up to 0.35 s (half the pivot) before the jump when the window allows (the roller is already opening to
  the rim as the shooter rises: 0.27 s); ends exactly where a following face action takes over (arrival into a screen);
  starts where the previous one ends (open-up after a screen);
- the turn keeps the original direction and size (integrated from the original heading);
- ramp actions go to the FRONT of the player's actions, chronological, shifted 0.1 s to cancel lookAngle's +-0.1 s padding;
  marked `"tb": "turn_budget-1"`; 1/60 s staircase (<= 9 deg steps) smoothed by the spring;
- engine-in-the-loop: re-dump and re-check, up to 3 passes (budget x 0.85 per pass).
Only the turning player's `actions` change: tracks, ball events, claims, screens and the other players stay byte-identical (tested).

`--palm` (the DROP branch's `BALL_PALM_GAP`): in a play without `catchV2`, a shot from a HELD ball drops both hands for 2-3
frames when the shot arms blend in (rig.ts legacy branch: grip dropped once `shootArm >= 0.01` while the shot arms still
weigh ~0; O2's palms fell 0.2 m at 7.77 s, gap 0.174 m). The existing engine opt-in `catchV2: true` keeps the grip until the
shot arms are fully in; `--palm` sets it only on such plays. In pb2v `--turn-budget` it is set on every branch when one needs
it (catchV2 changes the sampler; the shared prefix must stay identical).

## 3. Results (real runs, this container)
| play (new id) | source | qc2 yaw ERROR | qc2 --no-skeleton | qc2 skeleton | test-play | ball suite | ball_state V2 | lint | installed |
|---|---|---|---|---|---|---|---|---|---|
| `lab-s2-zoom-tb` | text2play `lab-s2-zoom` (never installed) | 1 -> 0 (1716 -> 504 deg/s) | rc 1 -> 0 | 1 -> 0 ERR (*) | 16/16 | 15/15 | 0 FAIL | rc 0 | yes |
| `lab-s2-wing-pnr-drop-tb` (+catchV2) | text2play owner sentence, DROP | 1 -> 0 (1528 -> 527) | rc 1 -> 0 | 3 -> 1 ERR (BALL_PALM_GAP fixed; TRUNK_INTERPENETRATION O2+X2 4.87 s pre-existing) | 14/14 | 15/15 | 0 | rc 0 | yes |
| `hammer-b-rim-ss-tb` | bbfix `hammer-b-rim-ss` (not installed) | 2 -> 0 (1693 -> 524) | ERR 4 -> 2 (approved hammer-b-rim: 3) | 4 -> 2 | 16/16 | 15/15 | 0 | 2 ERR = source | yes (no-regression rule, as bbfix -ss) |

(*) `lab-s2-zoom(-tb)`: the V3.3 skeleton solve crashes before and after (`motion33.ts presentSpot`: a HAND-OFF from a
legacy-fallback passer has no V3.3 body, non-null assertion) -> qc2 reports SKELETON_DUMP and skips the skeleton checks;
the zoom play therefore cannot be rendered with v33 athletes until that engine guard is fixed (pre-existing, not touched).

Owner sentence through pb2v (`--turn-budget`): phases 1-4 PASS; phase 5 BODY_YAW_RATE and BALL_PALM_GAP gone (DROP and SWITCH
yaw events fixed); **still FAIL** on `TRUNK_INTERPENETRATION O2+X2` 4.87 s (0.10 s at the 0.10 s limit: X2 chases over the
screen through the dribbler, centres 0.55 m apart) — a text2play scheduling issue for bbintel, not a turn.
Without the flag pb2v writes byte-identical plays (compared on the owner sentence).
**Update (ownerfix, wave 4)**: the TRUNK_INTERPENETRATION is fixed in bbintel (`tools/lab/bbintel/def_avoid.py`, engine-path defender
avoidance): the owner sentence now passes pb2v `--turn-budget` phases 1-5 on DROP and SWITCH (and BLITZ of the 3-branch family).

## 4. Limits
- Only qc2-flagged events (>= 4 frames above 1080 deg/s) are re-authored by default; shorter 2-3 frame spikes stay (e.g.
  `lab-s2-zoom` O1/O4 5.97 s: a back-and-forth target flicker with ~0 net turn at the layup, not a turn — a different defect).
- The ramp is planned on the rig heading (what qc2 and the legacy rig draw). compile33 (v33 athletes) reads face actions
  with last-match / no padding and >= 0.25 s stand pieces, so in v33 the ramp is quantised and 0.1 s earlier; measured on
  `lab-s2-wing-pnr-drop-tb` (O4 legacy-fallback in V3.3): the rendered chest yaw follows the ramp (114 vs 70 deg at release).
- A squeezed window (< the planned time) raises the peak above 540 deg/s (reported as `planned_peak`).

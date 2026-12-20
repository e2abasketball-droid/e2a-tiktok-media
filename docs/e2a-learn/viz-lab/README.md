# E2A Learn VIZ-LAB v1 (V004, 20 Dec 2026)

A reusable, **data-driven** tactical visualisation library for E2A Learn. Every graphic is computed from the play's real
data (player tracks, ball events, marks) at the moment it is shown. Nothing is a decorative circle pretending to be a
measurement. Status of everything here: **REVIEW_REQUIRED (coach)**. No master was re-rendered or changed.

| Layer | File | What it is |
|---|---|---|
| Metrics (pure Python) | `template/learn/lib/viz_metrics.py` | 18 functions `M[name](play, ...) -> dict` + 18 ov3 mappers `OV_PRESETS[name](play, shot, ...)` |
| 2D previews | `template/learn/lib/viz_preview.py` | one SVG per metric from play data (< 50 ms; no engine, no master frame) |
| 3D engine types | `template/src/t3d/vizlab3d.tsx` | 4 new opt-in ov3 types: `vzField`, `vzLane`, `vzVectors`, `vzAngle` (registered in `overlays3d.tsx`) |
| Accuracy audit | `template/learn/lib/viz_audit.py` | metrics vs facts the masters' play files already state |
| Real-engine jobs | `template/learn/lib/viz_stills.py` | props COPIES via the teach_overlays CLI + jobs for `learn/tools/stills_multi.mts` |
| Tests | `template/learn/tools/tests/test_viz_metrics.py`, `test_viz_preview.py`, `test_teach_overlays.py` | positive/negative fixtures for every metric, mapper validation, accuracy floors |
| Previews | `docs/e2a-learn/viz-lab/previews/*.svg` + `examples.json` | the 18 catalogue examples on real plays (2D, from data) |

Court convention: repo axes, metres, rim (0, 1.575), baseline y = 0, half-court y = 14, sidelines x = ±7.5. Python
positions are linear between waypoints (same as `learn_qa.py` / `teach_overlays.py`); the engine uses its spline
`posAt`, so a live engine number can differ from the Python number by a few centimetres.

## 1. Closeout distance label fix

Problem: `coverage3d.tsx` `closeout` drew its "x.x m" label with a hard-coded `yawAxes(90)`, so from the usual Learn
cameras (orbit yaw 0 to −24) it lay rotated 90° and was unreadable (e.g. E2AL-020 shot 05-ex2), which is why
`teach_overlays.closeout` had `label: False`.

Fix (opt-in, no default change):
- `CloseoutOv` gets `labelYaw?: number` (camera yaw the label is read from) and `labelOff?: V2` (offset, default the old
  `[0, 0.75]`). When `labelYaw` is absent the code path is the old one (`yawAxes(90)`, same offset), so every master
  that shows the label today (E2AL-020: 00-open, 01-intro, 02-start, 03-read, 04-ex1; E2AL-028: 11-ex8, all `label:
  true` without `labelYaw`) renders exactly as before. Render-lock evidence below.
- `teach_overlays.camera_yaw(shot, t)` reads the shot's orbit keyframes (interpolated); the closeout preset is back to
  `label: true` with `labelYaw` = camera yaw at the catch (`label=false` turns it off).
- Evidence (`/mnt/project-files/E2A_LEARN/V004/VIZLAB/stills/`): `closeout_yaw90.jpg` (label on, historical yaw 90:
  "3.7 m" lies sideways) vs `closeout_labelyaw.jpg` (same frame, `labelYaw` = camera yaw: reads upright).
  Render lock: E2AL-020 04-ex1 (a master with `label: true`) rendered from this branch and from the integration
  branch (5688332, main checkout): `lock_020_04-ex1_branch.jpg` == `lock_020_04-ex1_reference.jpg` (ImageMagick AE 0,
  identical md5).

## 2. Catalogue (18 experiments)

Legend: **3D** = engine overlay available (existing type or new `vz*` type) and shown on a real master shot;
**3D-map** = ov3 mapping exists and validates, not yet shown in a still; **2D** = preview only. None discarded.

| # | Experiment | Metric (`M[...]`) | What it measures (from data) | Engine mapping | Status | Teaching value (1-5) |
|---|---|---|---|---|---|---|
| 1 | Passing Lane Visualizer | `passing_lanes(play, t, passer)` | each pass of the ball holder: closest defender to the segment (both 15 % ends ignored); open ≥ 1.0 m | `vzLane` × n (gold open / coral closed, live clearance label) | 3D | 5 |
| 2 | Spacing Heatmap | `spacing_heatmap(play, t)` | per 0.75 m cell, metres to the nearest defender (cap 4 m; engine lights pockets > 2.2 m); mean / min attacker pair distance, hull area | `vzField mode:'open'` | 3D | 4 |
| 3 | Defensive Gap Detector | `defensive_gaps(play, t)` | gaps between NEIGHBOURING defenders (Gabriel graph), width, drivable > 2.8 m | `defSep` + `openSpace` at the gap | 3D-map | 4 |
| 4 | Screen Angle Visualizer | `screen_angle(play, screener, user, t0, t1)` | cutter's closest approach to the screener (tight ≤ 1.0 m), approach/exit headings, turn in degrees, exit vs rim | `vzAngle` + `route` | 3D | 4 |
| 5 | Player Separation Indicator | `player_separation(play, a, b, t0, t1)` | distance series, max/min and when | `defSep` (existing live metres) | 3D-map | 3 |
| 6 | Driving Lane Detector | `driving_lanes(play, t, driver)` | rim line + left/right (±25°) lanes, clearance of each, best lane | `vzLane` × 3 to court points | 3D | 5 |
| 7 | Help Defense Visualizer | `help_defense(play, t, driver)` | each defender's distance to the driver→rim line, first helper on the line, the man he left (matchup 1 s earlier) | `covLink` + `ring` + `defSep` | 3D | 5 |
| 8 | Closeout Distance Indicator | `closeout_distance(play, defender, shooter)` | real route from the pass to arrival (≤ 1.3 m), LATE vs the shooter's next action | `closeout` + `labelYaw` (fixed) | 3D | 5 |
| 9 | Weak-Side Rotation Map | `weak_side_rotation(play, t0, t1)` | weak-side defenders' movement toward the ball line; rotated > 1 m | `prevMarks` (start spots + arrows) | 3D-map | 4 |
| 10 | Defensive Recovery Tracker | `defensive_recovery(play, d, a, t0)` | worst separation and the time to get back within 1.2 m | `defSep` (coral if never back) + `route` | 3D-map | 4 |
| 11 | Transition Advantage | `transition_advantage(play, t)` | players of each team closer to the attacked rim than the ball (auto rim on full court) → "3v2" | `numAdvantage` | 3D | 5 |
| 12 | Numerical Advantage | `numerical_advantage(play, t, r, exclude)` | attackers vs defenders around the ball, or the whole floor minus tied-up players (4v3 behind a blitz) | `numAdvantage` | 3D | 5 |
| 13 | PnR Coverage Visualizer | `pnr_coverage(play, handler, screener, t_screen)` | classify drop / hedge / blitz / switch / ice / level from geometry only (rules below) | `defSep` + `ring` + `floorText` label | 3D | 4 (5 for drop/switch/ice) |
| 14 | Open Shot Window | `open_shot_window(play, shooter)` | catch (or gather) → release seconds, closest defender at both ends, contested < 1.2 m | `shotWindow` | 3D-map | 4 |
| 15 | Defensive Attention Vectors | `defensive_attention(play, t)` | ball-you-man angle per defender (matchups at play start); > 150° = cannot see both. Assignment geometry, NOT eye tracking | `vzVectors` | 3D | 4 |
| 16 | Off-Ball Movement Trails | `off_ball_trails(play, t0, t1)` | paths of players without the ball, length and speed | `route` (`trail`, `decay`) | 3D-map | 3 |
| 17 | Potential Passing Options | `potential_passing_options(play, t)` | ranking: lane clearance × receiver space / length | `passLane` + `ring` (top 2) | 3D-map | 3 |
| 18 | Court Occupancy Map | `court_occupancy(play, t0, t1, team)` | seconds per 1 m cell (10 Hz) and zone shares (paint, corner, wing, top, mid) | `vzField mode:'occupancy'` | 3D | 3 |

All 18 are implemented with tests and a 2D preview; all 18 have an ov3 mapping that passes `teach_overlays.validate`.

### PnR coverage rules (geometry only; never reads play names or `learnMeta`)
`depth` = screener's defender distance to the rim minus the screener's at the screen; `max_out` = its maximum in 1.5 s;
`double` = seconds both defenders are within 1.8 m of the handler before he releases the ball; `swap` = seconds the
screener's defender is the handler's nearest defender while the handler's own defender is > 1.6 m away; `use` = handler
movement toward the screen. Order: switch (swap ≥ 1 s) → ice (use < 0) → drop (no double, depth < −1 m) → blitz (double,
big above the screen and no retreat before the release) → level (double, |max_out| ≤ 0.4 m) → hedge (double, above the
screen, then back). Family: contain (drop, ice) / show (hedge, blitz, level) / switch.

## 3. Accuracy against known facts (`python3 template/learn/lib/viz_audit.py /tmp/learnreg/props_cur`)

| Check | Ground truth | Result |
|---|---|---|
| PnR coverage, exact | generator label (`learnMeta.pnr.coverage`, E2AL-004/007/009/029) + E2AL-044 play names (drop, blitz ×4, switch ×2) | **26 / 37** (70 %) |
| PnR coverage, family | same | **34 / 37** (92 %) |
| Transition advantage | `n_XvY` marks (E2AL-038, 059) | **7 / 8** (059 "2v1": geometry counts a third attacker ahead of the ball) |
| Potential passing options | the pass actually made 0.3 s later (1,446 half-court passes) | rank 1: **44 %**, top 2: **69 %** (chance ≈ 25 % / 50 %) |
| Help defense | defender tagged `help`/`tag` by the generator during a real drive (54 cases) | among the 2 closest to the drive line: **65 %** |

Confusion (PnR): drop→drop 10, switch→switch 4, level→level 2, ice→ice 2, blitz→blitz 5, hedge→hedge 3;
**hedge→blitz 6, blitz→hedge 2** (the two "show" coverages look the same until the big's recovery, which on these
plays often happens after the pass), switch→drop 1 (004 switch-bad: the late switch never happens on the floor),
ice→switch 1 (004 ice-bad: the failed ice ends in a switch), drop→switch 1 (004 nocall: no call, the big ends up on the
ball). The three family errors are blown coverages where the geometry shows what happened, not what was called; that is
useful for a "called vs executed" lesson but must be labelled as such. **Recommendation: show the hedge/blitz split only
with coach confirmation; drop / switch / ice / level labels are reliable on these plays.**

## 4. Real-engine before/after (project folder, not in the repo)

`/mnt/project-files/E2A_LEARN/V004/VIZLAB/` — `stills/*_before.jpg` (master as is) / `*_after.jpg` (props copy with the
experiment alone, `--replace`), `contact_sheet.jpg`, `previews_sheet.png`, `NOTES.md`, `audit.json`. Built with:
```
python3 template/learn/lib/viz_stills.py /tmp/learnreg/props_cur /tmp/vizlab/st
cd template && flock /tmp/e2a_render.lock env PUBLIC_DIR=/home/user/e2a-tiktok-media/template/public \
  npx tsx learn/tools/stills_multi.mts /tmp/vizlab/st/jobs_0.json      # jobs_1, jobs_2, jobs_lock
```

## 5. API / reuse guide

```python
import sys; sys.path.insert(0, 'template/learn/lib')
from viz_metrics import M, OV_PRESETS
from teach_overlays import validate
r  = M['driving_lanes'](play, t=3.3, driver='O3')            # {'lanes': [{'name','end','clearance','by','open'}], 'best': 'rim'}
ov = OV_PRESETS['driving_lanes'](play, shot, t=3.3, driver='O3')   # ov3 list in SHOT time (labels follow the shot camera)
assert validate(ov, play, shot) == []
shot['ov3'] += ov                                            # on a COPY of the props
```
CLI (props copy; the master's props are never modified):
```
python3 template/learn/lib/teach_overlays.py <props.json> <shotId> driving_lanes t=3.3 driver=O3 --out copy.json [--replace]
python3 template/learn/lib/viz_preview.py <props.json> <play> pnr_coverage handler=O1 screener=O5 t_screen=2.05 --out p.svg
```
ov3 examples (shot-local `from`/`to`; `t0`/`t1`/`dstAt` are play seconds):
```json
{"type":"vzLane","src":"O3","dst":[0.29,1.85],"thr":1.0,"w":0.45,"label":true,"labelYaw":-10,"from":4.6,"to":7.0}
{"type":"vzField","mode":"open","cell":0.75,"cap":4,"from":2.0,"to":6.0}
{"type":"vzField","mode":"occupancy","team":"O","t0":3.52,"from":0,"to":17.4}
{"type":"vzVectors","ids":["X1","X2","X3","X4","X5"],"pairs":{"X1":"O1","X2":"O2"},"cone":150,"from":3,"to":6}
{"type":"vzAngle","at":"O5","user":"O1","t0":1.4,"t1":3.2,"labelYaw":0,"from":3.5,"to":11}
{"type":"closeout","id":"X3","t0":2.328,"t1":3.94,"label":true,"labelYaw":-10,"from":4.6,"to":13.1}
```
New engine types are pure functions of play time + overlay age, depth-tested, depthWrite off, polygonOffset, lifted
8-16 mm (same recipe as `coverage3d.tsx`). They render only when a props file asks for them.

## 6. Usefulness ranking and recommended uses

1. **Closeout distance** (late / in time, metres) — closeout, shooting, help-and-recover lessons. Now readable.
2. **Help defense** — drive-and-kick, "who leaves whom" (E2AL-020 family).
3. **Driving lanes** — attacking closeouts, gap attacks; pairs well with 3.
4. **Passing lanes** — skip/kick reads, press break; the live clearance number makes "open" concrete.
5. **Transition / numerical advantage** — 3v2, 2v1, 4v3 behind a blitz (validated against marks).
6. **PnR coverage** — labels for drop/switch/ice/level; hedge vs blitz only with coach confirmation.
7. Spacing heatmap, defensive gaps, attention vectors — good for freezes (one idea at a time, max 2 overlays: owner rule 5).
8. Screen angle, recovery, separation, weak-side rotation, open shot window — detail views for slow-motion replays.
9. Off-ball trails, passing options, court occupancy — better in the platform / coach tools (2D) than in the video.

Limitations: matchups are inferred from positions (play files hold no matchup table); thresholds (1.0 m lane, 1.2 m
contest, 2.8 m gap, 150° cone) are coaching heuristics to be confirmed by a coach; Python uses linear interpolation
between waypoints.

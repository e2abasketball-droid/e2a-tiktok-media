# Innovation Lab: integration wave (2026-12-20, branch `lab/integ`)

This page explains how the Wave A Lab systems connect to the engine and to each other. Everything here is **opt-in**:
without the new fields, the engine renders exactly the same as before.

## Diagram

```mermaid
flowchart LR
  subgraph DATA[Play data]
    PLAY[tactical/plays/*.json] --> SAMPLE["sample(play,t)<br/>tactical/play.ts"]
  end
  subgraph ENGINE[Tactical3D.tsx: one frame]
    EP[Episode3 + shots] --> TIME[shot, local time, remap -> pt]
    TIME --> CAM["camera3At(...)<br/>t3d/camera3d.ts"]
    TIME --> SCENE[Scene3D]
    CAM --> SCENE
    SCENE --> OV{"ep.stableOverlays?"}
    OV -- no --> OV3[Overlays3D, index keys]
    OV -- yes --> SOV["StableOverlays3D<br/>lab/stable (stable keys)"]
    SCENE --> VIQ{"shot.vi?"}
    VIQ -- yes --> VI3D["VI3D (keyed subtree vi:shot)<br/>lab/vi/VI3D.tsx"]
  end
  SAMPLE --> AN["analytics.ts<br/>viTimeline + hysteresis"] --> VI3D
  CAM --> P3D["project3d.ts<br/>makeProjector / unproject"]
  P3D -- "clampFloorLabel (safe area)" --> VI3D
  P3D -- "playerScreen(ep,t,id)" --> MG["MG library (screen px)<br/>OpenPlayerCallout, AdvantageBadge, PathReveal"]
  subgraph QC[qc2.py: one report, ERROR / HEURISTIC / HUMAN]
    Q1[ball_control + rules_ext] --- Q2[ball_state + fiba_travel]
    Q3[overlay_key_audit: props] --- Q4[overlay_flicker: mp4 + ring track]
    Q5[qc-floor-flicker: mp4] --- Q6[audio_qc2 analyze: stems]
  end
  PLAY --> Q2
  EP --> Q3
  RENDER[rendered mp4 / stems] --> Q4
  RENDER --> Q5
  RENDER --> Q6
```

## 1. Visual Intelligence hook (engine, opt-in)

- `template/src/t3d/Tactical3D.tsx`: new optional field `Shot3.vi = {layers, yaw?, scale?, focus?, maxLanes?, labels?}`. When it
  is present, `<VI3D>` is rendered inside the same `Scene3D` as the overlays (single view, and the top pane of a split). It sits in
  its own keyed subtree (`key="vi:<shot id>"`). Inside VI3D every entity already has a stable key (`role:X4`,
  `closeout:X3>O3`, ...), the same rule as `StableOverlays3D`. So VI elements cannot take over overlay objects, and overlays
  cannot take over VI objects (this was the Last Man flicker mechanism).
- `yaw` defaults to the camera yaw of the frame, so floor labels read upright for the camera that renders them.
- Without `shot.vi`, `viFor()` returns `null` and only an empty child slot is added next to `<OV/>`, so the three.js scene is
  the same. This was checked by reading the code, not by comparing renders pixel by pixel (see Limitations).
- **Label clamp (fixes "LOW MAN label cut off at the frame edge")**: `VI3D` takes `cam` / `viewW` / `viewH` / `safe`. Each floor
  label's 4 corners are projected with the engine camera. If the box leaves the safe rect (9:16 default = the MG library `SAFE`:
  60 / 220 / 930 / 1500 px), it is moved on screen and its centre is unprojected back onto the floor (`clampFloorLabel`,
  3 iterations). Tactical3D passes the camera. `VILab3D` now passes it too.

Use in an edit generator: add `'vi': {'layers': ['roles', 'closeout', 'shot'], 'scale': 1.3}` to a shot. Example props:
`tools/lab/integ/gen_integ_props.py`.

## 2. 3D -> screen for the Motion Graphics library

`template/src/lab/project3d.ts`, pure TS with no three.js:
- `makeProjector(cam, W, H)` gives `project([x,y,z])` → `{x, y, nx, ny, depth, visible}` and `unproject(px, py, z)` → floor point.
  It uses the CameraSync rules (lookAt, vertical fov, roll as rotateZ). W3 is a rotation, so the math stays in court coordinates.
- `shotViewAt(ep, t)` follows the Tactical3D timing rules (shot by anchor, local time, remap, `camera3At`).
- `playerScreen(ep, t, id, {z})`, `playerScreenAt(play, pt, cam, id)`, `pathScreen(cam, courtPts)` (for `PathReveal` with
  `routeOf`), `clampFloorLabel`, `SAFE_9x16`.
- Tests: `node --experimental-strip-types src/lab/project3d.test.mts` (6 tests). Each one is compared against a real three.js
  camera. The first test is the exact parity case of `tools/tests/test_lab_smart_camera.py` (`lab-camera-parity.mts`).
  Max |dNDC| < 1e-9 over 5 yaws × 3 pitches × 3 rolls × 2 aspects.
- Demo comp: `template/src/lab/integ/IntegDemo.tsx` (own entry `src/lab/integ/entry.tsx`, `Root.tsx` untouched) =
  `Tactical3D` + MG callouts that are re-anchored to a player every frame. The distance shown is measured from the same sample.

## 3. QC wiring (`tools/lab/qc/qc2.py`)

New adapters run when their inputs exist. They only adapt the Wave A tools and never re-implement them:

| input | tool | class mapping |
|---|---|---|
| `--play` (+ `--feet`) | `tools/lab/ball/ball_state.py` + `fiba_travel.py` | FAIL with basis provable / bound / feet = ERROR. Heuristic FAIL and WARN = HEURISTIC |
| `--props` | `tools/lab/qc/overlay_key_audit.py` | high-severity hand-over without `stableOverlays` = ERROR. `unknown` = HEURISTIC. Narration-anchored shots = HUMAN |
| `--mp4 --ring-track T` | `tools/lab/qc/overlay_flicker.py track` | blink / dropout in steady spans = ERROR. Weak span = HEURISTIC |
| `--mp4` (+ `--floor-spans`) | `template/scripts/qc-floor-flicker.py` | bad frames = ERROR. Blinks in frozen spans = ERROR. Dips = HEURISTIC |
| `--voice --music` (+ `--sfx --words --mix`) | `tools/lab/audio/audio_qc2.py analyze` | ERROR = ERROR, WARN = HEURISTIC, HUMAN = HUMAN |

Regression battery (`tools/lab/qc/regressions/cases.py`) adds R29–R38 and C06–C10. **The 4 measured THE LAST MAN flicker
defects are R29–R32** (V001 s2 O3; V002 h1 O3, s2 O3, w1 X3), run on `tools/tests/fixtures/lastman_overlay/v{1,2}-shots.json`.
These fixtures hold only shot timing and ov3: plays, words and audio were stripped. A test checks that the audit finds exactly
those 4 ERRORs and no others. R33/R34 reproduce the measured video patterns (1 frame in 4, 7-frame dropout) through
`overlay_flicker`. C06 (same V002 edit with `stableOverlays: true`) must give no ERROR.

## 4. Commands

```bash
python3 -m pytest -q tools/tests tools/lab/qc/test_overlay_flicker.py tools/lab/playbook/tests
cd template && node --experimental-strip-types src/lab/vi/analytics.test.mts && node --experimental-strip-types src/lab/project3d.test.mts && npx tsc --noEmit -p .
python3 tools/lab/integ/gen_integ_props.py /tmp/lab/integ/props       # prints the key frames
npx remotion bundle src/lab/integ/entry.tsx --out-dir /tmp/lab/integ/bundle
flock /tmp/lab/render.lock npx remotion still /tmp/lab/integ/bundle IntegDemo out.png --props=/tmp/lab/integ/props/vi_right.props.json --frame=25 \
  --gl=swangle --timeout=240000 --browser-executable=<headless shell>
python3 -I tools/lab/qc/qc2.py --play lab-lm-right --props P.json --mp4 V.mp4 --ring-track T.json --voice v.wav --music m.wav --out /tmp/qc2/x
```

## 5. Limitations

- No pixel-for-pixel comparison was run for "no `shot.vi`" against the previous engine (it would need two renders of the
  same frame on two checkouts). The claim rests on the code path: only a `null` child is added.
- The label clamp moves a label, but it does not move the ring under the player. A ring on a player at the frame edge can still
  be partly cut, which is correct: the player is there.
- The `shot` layer reports the current shooter or holder. In the demo it labels the driver "CONTESTED" during the drive, which
  is more information than a final reel should show (Visual Standard: max 2 tactical overlays). Pick layers per shot.
- `project3d.ts` ignores the `sceneFx` screen transforms (punch-in scale / whip `translateX`) that Tactical3D applies to the 3D
  layer. Inside a punch-in, the screen anchor must be scaled the same way.

## 6. Evidence produced in this wave

- Renders (Showroom `visual_intelligence/INTEG_*`, see `INTEG_README.md` there): 1 clip of 3.6 s (lab-lm-right, roles +
  closeout + shot) and 3 stills (lab-lm-wrong at the same frame 61, LOW MAN before/after, MG callout anchored to O3).
- `qc2.py` on that clip + play + props: ERROR 2. The first is `RT_AUDIO` (the clip was rendered `--muted`). The second is
  **`BALL_DOUBLE_DRIBBLE` on lab-lm-right, a real data finding**: `play.ball` has dribble 0–0.62 s, a 0.04 s non-dribble hold
  0.62–0.66 s, then dribble again 0.66–2.40 s for O2. ball_state calls this provable (FIBA 24.1.3). The play is a verbatim copy
  of THE LAST MAN play (claude/project-thread-b40wnr). The 1-frame hold is probably an authoring split at the DRIVE mark, but
  the data does say "dribble ended". It was not fixed here: plays are never overwritten. Fix it in the source generator by
  merging the holds. floor-flicker: 0 bad, 0 blinks. overlay_key_audit: 0 hand-overs (stableOverlays on).
- Label clamp: labels pushed into the same band can stack (RECOVER over LOW MAN late in the clip). Next step: a screen-space
  de-overlap pass between labels.

## 7. Wave D (`lab/integ2`): Wave C pieces in one Tactical3D episode (all opt-in)

**Engine (opt-in, pass-through only)**: `template/src/t3d/Tactical3D.tsx` `Shot3.vi` gains `deoverlap?: boolean`,
`budget?: number`, `budgetPriority?` and forwards them to `VI3D` (which already implemented them, Wave C vi2). `vi.layers` is
typed `VILayer`, which already includes the vi2 layers `screen | pnr | corners | rotations`, so they are reachable from any shot.
Absent fields = `undefined` = VI3D defaults (`deoverlap=false`, no budget).
**Pixel proof (replaces the §5 code-path-only claim for shots with `vi`)**: IntegDemo stills of `vi_right` f61 and `vi_wrong` f25
(`gen_integ_props.py`, shot.vi without the new fields), bundle before vs after the change: PNG md5 identical, max abs diff 0.

```json
"vi": {"layers": ["rotations", "closeout", "roles"], "budget": 2, "deoverlap": true, "scale": 1.3}
```

**Cut planner**: `cut_planner.plan(..., rim_optional=True)` / CLI `--rim-optional` (default off, default output unchanged; the
`rim_optional` key is written only when on). In tight `player` shots the rim of the shot flight is not required (a rim named by
the narration still is). Measured on the 6-play table (`cinematic/CUT_PLANNER.md`, new column): **no size gain** (-0.9..+0.1
points), because the ball's flight to the rim keeps the rim area in frame anyway. Tests: 2 new (33 pass in
`test_lab_cut_planner.py` + `test_lab_smart_camera.py`).

**Demo**: `python3 -I tools/lab/integ/gen_integ2_props.py OUT` (cut-planned camera on `lab-lm-right-v2` 1.9-5.9 s over 4 s +
shot.vi above + `stableOverlays: true`, silent `bhbs/silence.wav`, render `--muted`) -> comp `IntegDemo`
(`src/lab/integ/entry.tsx`). Rendered 120 frames at concurrency 2 under the lock (6 min). Results:
- qc2: ERROR 1 = `RT_AUDIO` (muted render, expected); HEURISTIC 29 (play motion tolerances + `RT_FORMAT`); HUMAN 6.
- qc-floor-flicker (through qc2): 120 frames, 0 bad, 0 blinks. overlay_key_audit: 0 hand-overs.
- overlay_flicker: `track` has nothing to measure (the track script follows `ov3` rings; this episode has none, the rings are
  VI). `auto` on two VI ring ROIs: 0 blinks, 0 dropouts; 1 jump at frame 49 = the LOW MAN ring of X4 removed in one frame when his
  role turns RECOVER (the label cross-fades, the ring does not fade). A real state change, but a visible pop: next step, fade VI
  rings like labels.
- The cut planner returns ONE elevated shot here (no shot event in this play: the planner only cuts to `player` before a shot).
- `rotations` draws only TAG / X-OUT / HELP-THE-HELPER moves (`rotmv:`); this play has LOW MAN / SPLIT only, so it is never
  active and the budget gives its 2 slots to closeout + roles. Use `roles` for Last Man reads.
- The planner frames offence + ball: weak-side defenders sit at the frame edge at the start. A VI-aware subject list (defenders
  named by the active VI layers) is the obvious next step.
Showroom: `SHOWROOM/visual_intelligence/integ2/` (clip, 2 stills, parity still, flicker crop, qc2 report, data).

## 8. Wave E (`lab/integ3`): VI ring fade + VI-aware cut planner subjects (both opt-in)

**VI3D ring fade** (`template/src/lab/vi/VI3D.tsx`, prop `ringFade`, default false): on a state-to-state change of a role (or
shot-window) ring, the previous ring fades out over `RING_FADE_S` = 0.25 s under its own stable key (`role:X4:r~`) while the new one
fades in. Helper `prevStateAt` (analytics.ts) is a pure function of the stable track and t. Engine file touched (opt-in pass-through
only): `template/src/t3d/Tactical3D.tsx` `Shot3.vi.ringFade` -> VI3D. Labels are unchanged (a label still swaps text at the change).
Pixel proof: integ2 props stills f45/f49/f52, bundle before vs after: md5 identical, max abs diff 0.
overlay_flicker auto (gold, X4 ring ROI) on the integ2 demo frames 40-60: before 1 dropout + jump f49 (138.8 px, coverage -98 % in one
frame); after 0 dropouts, largest one-frame step 41 %, but 3 small "jumps" f53-55 (39/92/41 px) = centroid of a < 0.9 % mask at the
end of the fade plus the gold closeout path entering the ROI (also seen before, f55). The jump test needs a coverage gate for fades.

**Cut planner `vi_subjects`** (`cut_planner.plan(..., vi_subjects=True | [layers] | {'layers', 'budget'})`, CLI `--vi-subjects
[LAYERS] [--vi-budget N]`; default off, `vi_subjects` key only when on): `template/scripts/lab/vi-refs.mts` exports, per defender,
the play-time windows where a requested VI layer references him (roles != on-ball, closeout defender, late/committed, rotation movers,
PnR defenders, screen user's defender, shot nearest defender; same stateAt fades and optional budget as VI3D). Windows are padded 0.3 s,
merged, and passed as windowed smart_camera subjects `X4@a-b` (new opt-in spec syntax in `subject_points`; plain ids unchanged).
lab-lm-right-v2 1.9-5.9 s (integ2 layers, budget 2): VI defenders in the 9:16 safe area 96.0 % -> 100 %, median player height
8.66 % -> 8.14 % (all 10: 8.63 -> 8.21). Bench: `tools/lab/camera/vi_bench.py`. Demo props: `tools/lab/integ/gen_integ3_props.py`.
Tests: +2 JS (analytics.test.mts, 21 pass), +4 pytest (37 pass in cut planner + smart camera). Showroom: `SHOWROOM/visual_intelligence/integ3/`.

## 9. Session 2 wave 2 (`lab/vis3int`): `shot.vis3` (opt-in)

**Engine (opt-in)**: `template/src/t3d/Tactical3D.tsx` `Shot3.vis3 = {layers, look, budget, yaw, scale, spot, pair, focus, labels,
deoverlap, avoidPlayers}` renders `VIS3D` (`src/lab/vis3/VIS3D.tsx`) in its own keyed subtree next to `shot.vi` (main view and split
view 1). Combined budget (`src/lab/vis3/budget.ts`): VI keeps its live layers, vis3 gets `min(vis3.budget ?? 2, 2 - viLive)`.
No `shot.vis3` = a `null` child. Pixel proof: integ3 props still f45, bundle before vs after: md5 identical, max abs diff 0.
Details, label layout port, gallery black-frame root cause and HELP LATE fix: `visual-intelligence/VIS3.md` § Wave 2 `vis3int`.

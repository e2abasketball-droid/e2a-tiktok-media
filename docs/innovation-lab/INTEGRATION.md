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

# Visual Intelligence 2.0 (Innovation Lab, project 03) — court-anchored graphics computed from the play

Status: **LAB PROTOTYPE / REVIEW_REQUIRED (coach)**. Branch `lab/vi3d`. No engine file, production default, approved play
or master was changed. Thresholds are coaching heuristics, not league rules.

## What already existed (reused, not duplicated)

| Where | What it does | Gap this project fills |
|---|---|---|
| `template/src/t3d/coverage3d.tsx`, `zonelinks3d.tsx`, `resp3d.tsx`, `zonev2.tsx` | zone coverage areas, links, responsibility maps, all anchored to real positions | they draw what the **episode declares**; no automatic reading of who is low man / split / tag |
| `template/src/t3d/advantage3d.tsx`, `dualthreat3d.tsx`, `advfx3d.tsx` (`separation`, `spaceReveal`, `corridor`) | numerical advantage, dual threat, live metres, passing corridor | the advantage and its players are **declared by the generator**; corridor has no closing-speed / interception model |
| `template/src/lab/LabTechniques.tsx` (`spaceOf`, T05 pass window) | 2D nearest-defender distance and a corridor shown only when clear | 2D only, one metric |
| `origin/claude/project-thread-yavgx0` VIZ-LAB v1 (`template/learn/lib/viz_metrics.py`, `template/src/t3d/vizlab3d.tsx`) | 18 Python metrics (static distance to segment, PnR coverage, help line...) + 4 ov3 types | Python + linear tracks; no velocities, no body orientation, no hysteresis, no rotation roles. Not in this branch's lineage, so nothing was copied; same court convention |

New here: a **pure TypeScript analytics layer on the canonical sampler** (`sample(play,t)`, spline positions AND
velocities, rig body heading) that **decides** the states, a **timeline with hysteresis** so states never flicker, and a
world-space 3D layer that only draws what the analytics decided.

## Files

| File | What |
|---|---|
| `template/src/lab/vi/analytics.ts` | pure module (no React): `viState`, `passingLanes`, `actualPassAt`, `attention`, `rotationRoles`, `advantages`, `closeout` / `autoCloseout`, `shotWindow`, `spacing` / `zoneOf`, `analyse`, `viTimeline`, `stableCat`, `stateAt`, constants `TH` |
| `template/src/lab/vi/analytics.test.mts` | 19 plain-assert tests (synthetic positive/negative fixtures + 4 real plays) |
| `template/src/lab/vi/VI3D.tsx` | `<VI3D play pt layers yaw scale focus/>` world-space layer; goes inside `Scene3D` like `<Overlays3D/>` |
| `template/src/lab/vi/VILab3D.tsx`, `entry.tsx` | Lab compositions `VILab3D` (one still/clip) and `VIGallery` (frame i = still i). Own entry: `Root.tsx` untouched |
| `tools/lab/vi_gallery.py` | props for the gallery (play, play time, camera, one layer per still) |
| `template/tactical/plays/lab-lm-right.json`, `lab-lm-wrong.json` | verbatim copies of The Last Man plays (`claude/project-thread-b40wnr`), only `id` changed + a note |

## Use

```
cd template && node --experimental-strip-types src/lab/vi/analytics.test.mts          # 19 tests
python3 ../tools/lab/vi_gallery.py /tmp/lab/vi3d/props                                   # props + jobs.txt
npx remotion bundle src/lab/vi/entry.tsx --out-dir /tmp/lab/vi3d/bundle
flock /tmp/lab/render.lock npx remotion still /tmp/lab/vi3d/bundle VILab3D out.png --props=/tmp/lab/vi3d/props/<job>.props.json \
  --frame=0 --gl=swangle --timeout=240000 --browser-executable=<headless shell>          # ~45 s per still, warm bundle
```
Render stills one by one (`VILab3D`). The `VIGallery` composition (frame i = still i, one process) is kept but produced one
black 3D frame twice (the first lab-lm-wrong frame) while the same job renders fine alone: do not trust it for deliverables.
In code: `const a = analyse(play, t)` (one instant) or `const tl = viTimeline(play, 30)` + `stateAt(tl, 'role:X3', t)`.

## Gallery

`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/visual_intelligence/` (private project folder): 10 stills (9 systems / states
+ the same roles frame from a second camera), `00_contact_sheet.jpg`, `README.md` (play, time, thresholds, limits per still).

## The systems (what is computed)

| System | Computation | Output states |
|---|---|---|
| Passing lanes | for each teammate of the holder: every defender's distance to the passer→receiver segment (ends ignored: 12 % passer side, catch handled as "denied"), his closing speed toward the closest point, ball arrival time at that point (8.5 m/s for potential passes; the actual pass uses its real t0→t1 and overhead arc, a defender under an arc above 2.7 m cannot block) and a kinematic reach (0.25 s reaction if still, 6 m/s², 6.5 m/s cap, 0.9 m reach) | `closed` (< 0.7 m) > `interceptable` (can reach before the ball) > `threatened` (< 1.6 m or catch denied) > `available` |
| Actual vs potential pass | `play.ball` pass events: the lane is ACTUAL from 0.6 s before the release to the catch | solid vs dashed |
| Defensive attention | **body orientation only** (rig heading, `bodyRowAt().heading`, the heading the validators check): ball / man inside a ±75° cone | `ball-and-man`, `ball-only`, `man-only`, `neither` (field `basis` says "not gaze") |
| Rotation roles | ball side from the holder; weak side = matchups (`players[].guards`) on the other side | `on-ball`, `help` (on the holder→rim line, own man > 3 m, not running back), `tag` (≤ 1.7 m from a non-assigned roller in the 4.2 m paint area), `low-man` (weak-side defender nearest the rim, < 4.8 m), `split` (inside the wedge ball→(own man, helper's man), in front of both, ≥ 1.4 m from each, balanced ≥ 0.55), `guess` (runs ≥ 1.5 m/s at the helper's man, and is nearer him, while the ball is held), `last-man`, `help-the-helper`, `x-out` (sprints at the pass receiver who is not his man, velocity within ~25°), `recover` |
| Advantage | separation (nearest defender > 2 m), ball-zone numbers (5 m), **weak-zone numbers** (weak-side attackers vs weak-side defenders not committed to the ball), late (holder's defender > 1.8 m once he has the ball), committed help (own man > 3 m), long recovery (0.25 s + (d − 1 m)/5.5 m/s > 0.9 s) | `2v1`, `3v2` ... |
| Closeout | receiver's assigned defender: straight path to a contest spot 1 m short of the shooter, time-to-contest from the same kinematic model; late if longer than the time to the next release (ball events) or catch + 0.5 s | `in-time` / `late` |
| Shot window | nearest defender distance now and after 0.5 s of closing (geometry, **never a probability**) | `open` (≥ 1.8 m and ≥ 1.2 m after), `tight`, `contested` (< 1 m) |
| Spacing | attacker pairs < 2.8 m, zone occupancy (corners, wings, top, mids, paint), driving lanes (rim line and ±25°) clear if no defender within 1.2 m | `crowded`, `open` lanes |

Stability: `viTimeline` analyses the whole play at 30 Hz once (memoised per play object), turns every entity into a
categorical track and applies `stableCat` (new state must persist 0.2 s, switching off 0.3 s). `VI3D` reads the stable state
and fades by time since the state began/ended. Test: no state shorter than 6 ticks, < 1 change per second per entity on the
4 test plays.

## Results on the test plays (from `analytics.test.mts`, all passing)

- `lab-lm-right`: X4 = `low-man`, X3 = `split` at SPLIT_SET, FORK and just before the pass (matches `play.lmRoles`);
  weak zone `2v1` (O3, O4 vs X3); closeout X3 → O3 `in-time`; O3 contested after the catch; **no X-out** over the whole play
  (the play note says assignments do not cross).
- `lab-lm-wrong`: X3's role track reads `split → guess` (stable, not a flicker); closeout `late`; O3 `open`; X3 flagged late.
- `horns-rp-a-help`: X4 `tag` on O5 just before kickOut and committed (left O4); actual pass O1→O4; O4 ≥ 1.8 m at the
  release (the play's own `open` claim); X4's closeout `late`.
- `spain-d-drop`: O1/O5 crowded at the ball screen, X5 (drop) on the help line, O1 `open` at the release.

## Engine integration (DONE in the integration wave, 2026-12-20: see `docs/innovation-lab/INTEGRATION.md`)

`Shot3.vi` is now implemented (opt-in) in `Tactical3D.tsx`, and floor labels are clamped into the screen safe area when the
camera is known (`VI3D cam=`; `VILab3D` passes it). The text below is the original proposal, kept for history.

### Original proposal

No engine file was touched. `VI3D` is a plain child of `Scene3D`, so the smallest opt-in hook would be in `Tactical3D.tsx`
where `<Overlays3D play={play} pt={pt} items={ov} />` is rendered: add next to it
`{shot.vi && <VI3D play={play} pt={pt} layers={shot.vi.layers} yaw={shot.vi.yaw ?? 0} scale={shot.vi.scale} />}` and a
`vi?: {layers: VILayer[]; yaw?: number; scale?: number}` field on `Shot3`. Without `shot.vi` the render stays byte-identical.
Left to the integrator.

## Limitations (honest)

- Rules are geometric heuristics: matchups come from `guards` (else greedy at t = 0); a scheme where assignments change by
  design (switch, zone) needs explicit matchups. Zone defence is not modelled.
- Lane model: potential passes are flat chest passes; lobs/bounce passes are only modelled for the ACTUAL pass. In man
  coverage many lanes read `closed`/`interceptable` simply because defenders deny: the layer shows the 3 best lanes and
  hides closed ones.
- Attention uses the simulated rig heading; the v33 renderer may turn the torso slightly differently. It is orientation, not
  vision.
- `low-man` is positional: it is also reported before the drive (the weak-side defender nearest the rim). `help` can also
  fire for a show/contain defender in a ball screen (horns X5).
- Play caches in `play.ts` / `rig.ts` are keyed by play id: synthetic plays need unique ids (the tests do this).
- Hysteresis has a cost: a state appears 0.2 s after the raw detection and is held 0.3 s (lm-wrong GUESS: raw 2.70–2.93 s,
  shown 2.87–3.23 s). For an edit, anchor the overlay to the stable track, or lower the dwell.
- ~~Floor labels are placed toward the camera; near the frame edge they can be clipped (LOW MAN in stills 02/03).~~ Fixed in the
  integration wave: with `cam` given, labels are clamped into the safe area in screen space (`src/lab/project3d.ts clampFloorLabel`).
- 3D quality was checked on stills only (no clip rendered). Floor labels are read from one camera yaw (passed by the
  composition); from a very different yaw they read rotated, like every floor label in the engine.

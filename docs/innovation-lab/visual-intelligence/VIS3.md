# vis3: Next Generation E2A Visual Engine (Lab S2, Team B, project 1.1)

Status: **LAB PROTOTYPE**. Branch `lab/vis3`. Only new files. No engine file, Tactical3D, VI3D, Root.tsx, play, default or
master was touched, so no pixel-parity check is needed. Thresholds are coaching heuristics (REVIEW_REQUIRED by a coach).

## Files
| File | What |
|---|---|
| `template/src/lab/vis3/space.ts` | pure space-control field: arrival time per player (0.3 s reaction with velocity drift, then 4 m/s² up to 7 m/s, closed form) → margin = defence arrival − offence arrival **in seconds** (never odds); `pockets` (connected open space, stable zone keys), `openArea`, `spaceDelta` (gained/lost cells), `contours` (marching squares), `marginAt` |
| `template/src/lab/vis3/layers.ts` | pure analytics: `superiority` (2v1/3v2 ball side, only defenders still engaged count), `mismatches` (needs `play.bodies` + `defAssign`; never guessed from names), `gaugeTrack` (live metres with a dead band), `screenWedge`/`wedgePhase` (user path vs defender path angle, "in the way" measured), `influenceCones` (body orientation only), `cutsOf`/`cutSpace` (space created = delta of the map), `drivesOf`/`driveHelper`/`positioningErrors` (HELP LATE, TOO DEEP), `advantageWindow` (post-screen time window + gap), `spotlightAt`, `vis3Timeline` (stableCat hysteresis, memoised) |
| `template/src/lab/vis3/VIS3D.tsx` | world-space renderers inside `Scene3D`; variants A/B/C/D per layer; max 2 layers enforced; `Spot2D` = screen-space spotlight |
| `template/src/lab/vis3/VIS3Lab.tsx`, `entry.tsx` | Lab comps `VIS3Lab` (still/clip) and `VIS3Gallery` (frame i = job i) |
| `template/src/lab/vis3/vis3.test.mts` | 25 plain-assert tests |
| `template/src/lab/vis3/probe.mts` | prints the stable tracks / screens / windows / cuts of any play |
| `tools/lab/vis3_gallery.py` | props for the comparison stills, showcase stills and the 2 clips |
| `tools/lab/vis3_sheet.py` | A/B/C sheets at full size and at 360x640 per cell + phone metric (signal / cover vs a no-layer baseline) |

## Use
```
cd template && node --experimental-strip-types src/lab/vis3/vis3.test.mts        # 25 tests
python3 ../tools/lab/vis3_gallery.py /tmp/lab/vis3/props                           # jobs.txt + gallery.json
npx remotion bundle src/lab/vis3/entry.tsx --out-dir /tmp/lab/vis3/bundle
flock /tmp/lab/render.lock npx remotion still /tmp/lab/vis3/bundle VIS3Lab out.png --props=/tmp/lab/vis3/props/<job>.json --gl=swangle ...
python3 ../tools/lab/vis3_sheet.py <png dir> <sheet dir>
```
In code: `<VIS3D play pt layers={['space']} variant={{space: 'D'}} yaw cam viewW viewH/>` inside `Scene3D`.
`VIS3Gallery` random black frame: root cause found and fixed in wave 2 (`vis3int`, below).

## A/B/C verdicts (phone = 360x640 downscale; signal = mean change of the changed pixels, cover = % of frame changed)
| Concept | A | B | C | D (round 2) | Verdict |
|---|---|---|---|---|---|
| Open-space map (horns, decision) | floor glow + navy veil: 41 / 17 % — muddy, veil reads as a stain | contour lines: 68 / 2.3 % — white frontier crosses the whole court, clutter | dot field: 86 / 1.9 % — strongest, crisp, reads at both heights | gold edge of the 0.5 s open zone + faint fill: 46–56 / 0.8–2.5 % — calmest, one shape | **D for reels** (one shape, on brand), **C for an explainer beat**; A and B not recommended |
| Spotlight / isolation (veer2 O1) | floor dim 133 / 89 % | screen vignette 127 / 88 % (dims players too) | dim + ring + light shaft (shaft invisible) | dim + ring | **A (or D with ring)**; shaft no value; B only as a cinematic transition |
| Numerical superiority (horns 2v1) | soft bubble 105 / 3.5 % (plate large at player height) | links + rings 118–139 / 2 % | rings + big plate-less numeral 29–44 — gold on wood unreadable | — | **B** (best at both heights); A good overhead; C not recommended |
| Help / influence cones (lm-wrong) | filled 35 / 2.6 % | outline arc 90 / 0.4 % overhead | gradient fan 19 — invisible | re-framed low camera tried | **B overhead only**; at player height none reads (white on light wood): not recommended for reels |

## Showcase stills (one per remaining layer, Mobile-First camera)
mismatch (veer2 after the switch: X1 +23 cm on O5), post-screen window (chicago-b O2, 0.6 s, gap 2.4 m), screen wedge
(chicago-b pin-down, 15° in the way), cut space (chicago-b backdoor), HELP LATE (chicago-v3 X4, as the play note says),
live gauge (veer2 O1–X5), space + superiority together (2-layer limit).

## Limitations (honest)
- Space model = reach time only (no ball, no "value" weighting beyond a useful-area mask). Pocket keys move zone as pockets move.
- Floor labels: opt-in `deoverlap` + `avoidPlayers` since wave 2 (`vis3int`); default still clamp-only.
- HELP LATE: one designated helper per drive (nearest to the drive line at start + 0.5 s, minus the switched post-fronter since wave 2).
- TOO DEEP is conservative (closeout slower than pass + 0.5 s) and is suppressed for any VI rotation role.
- Mismatch only on plays with `bodies` (12 plays). Cones/attention use the simulated rig heading, never gaze.
- Phone metric has no player mask: "dims players" is judged by eye.


## Wave 2 `vis3int` (branch `lab/vis3int`, 2026-12-21)

### 1. Label layout port (opt-in) — `template/src/lab/vis3/labels.ts`
`<VIS3D deoverlap avoidPlayers .../>` (also `VIS3Lab` props and `shot.vis3`). Labels are pushed in place as before and recorded;
with `deoverlap` they go through `vi/labelLayout.deoverlapLabels` (fixed order: errors first, then the requested layer order,
then key; continuous push, no per-frame state). `avoidPlayers` adds every player's standing body box (`bodyRect`) as an obstacle,
so a label slides to the feet instead of sitting on a torso (also with a single label). Absent = clamp-only, as before.

### 2. `shot.vis3` in Tactical3D (opt-in) — engine file touched: `template/src/t3d/Tactical3D.tsx`
```json
"vis3": {"layers": ["space"], "look": {"space": "D"}, "budget": 1, "scale": 1.3, "deoverlap": true, "avoidPlayers": true}
```
Fields: `layers`, `look` (A/B/C/D per layer), `budget`, `yaw`, `scale`, `spot`, `pair`, `focus`, `labels`, `deoverlap`,
`avoidPlayers`. Rendered in its own keyed subtree (`vis3:<shot id>`) inside the main Scene3D and the split's first view (same
places as `shot.vi`). **Combined budget** (`template/src/lab/vis3/budget.ts`): `shot.vi` keeps its live layers (its budget picks
at that instant, else every listed layer), vis3 gets `min(vis3.budget ?? 2, 2 - viLive)` layers in listed order, so VI + vis3
<= 2. **Pixel parity**: IntegDemo still f45 of the integ3 props (shot.vi, no vis3), bundle before vs after: md5 identical
(`c12d56e2…`), max abs diff 0.

### 3. VIS3Gallery random black frame — ROOT CAUSE + fix
`t3d/Probe.useAssets` calls `setLogo(img)` and `continueRender(h)` in the same tick. React commits the logo later, so for a moment
there is no pending delayRender while the comp still renders `null` (Scene3D not mounted, so its glb / ThreeCanvas handles are not
taken yet). A screenshot taken in that window is an empty (black) page. `VIS3Gallery` remounts its child every frame
(`key={f}`), reopening the window on every frame, hence "random". Same class as the earlier `useGlbs` fix (release only after
commit). Fix (Lab only, engine hook unchanged): `template/src/lab/stable/useAssetsCommitted.ts` releases in a passive effect after
the commit that renders with the logo; `VIS3Lab` uses it.
Regression probe (2D, no WebGL): comp `VIS3AssetsRace` (`src/lab/vis3/raceProbe.tsx`) intercepts `window.remotion_renderReady`
and logs whether the content is in the DOM at the instant the frame becomes ready. 12 remounting frames, concurrency 2: engine hook
**7–9 frames ready while empty** (two runs), committed hook **0**. In those runs React still won the race on every pixel (0 empty
frames in either mp4), which is why the black frame is intermittent; the probe measures the window, not luck.
Other comps with the same pattern (not changed, engine/production): `VIGallery`/`VILab3D`, `Course3D`, `AnimLab`, `ChoreoLab`.

### 4. HELP LATE X1 vs X4 in `switch-b-drive`
Cause: the designated helper was "nearest off-ball defender to the drive line". After the switch, X1 fronts O5 in the lane (play
claim: X1 near O5 at `deny`), so geometrically he is nearest, then drifts off the line as O1 drives past him. The static `guards`
matchups do not follow the switch. The play says "X4 rotates late" (X4 role: "low man, late help").
Fix (narrow, `layers.ts driveHelper`): skip a defender whose assigned man is the driver (he switched off him) and who has been
within 1.5 m of an attacker standing in the drive lane since 1.0 s before the drive. Result: X4, HELP LATE 6.33–6.53 s (stable
track 6.47–6.80 s). Scan of all 194 plays with drives, before vs after: **2 changed** — `switch-b-drive` X1→X4 (matches the play)
and `gortat2-a-seal` X1→X4 (play: "X1 chases over and trails … X4 stays home; O1 layup", X4 role "low man: stays home or helps")
→ **coach review**. Broader rules tried and rejected: occupancy without the switch condition changed 9 plays (X2→X1 in 6 Spain PnR
plays: wrong, the tagger / back-screener's defender), + a "trailing defender" rule changed 27.

### 5. Demo
`python3 -I tools/lab/integ/gen_vis3int_props.py OUT --play lab-s2-pnr-hedge --t0 2.0 --t1 8.0 --switch 5.8` → cut planner
(one elevated shot here: no shot event to cut to `player`), split at 5.8 s (same camera, continuous remap, no visible cut): space
look D while the hedge opens the floor (9 → 21 m² of ≥ 0.5 s open space), then superiority look B on the 3v2 (5.9–7.5 s) with
`deoverlap` + `avoidPlayers`; `stableOverlays: true`; comp `IntegDemo` (`src/lab/integ/entry.tsx`), render `--muted`.
First try on `horns-rp-a-help` rejected before rendering the clip: its open space and its 2v1 peak at the same instant (6.3–7.2 s),
so "space then superiority" showed an empty floor or a fading label (2 stills checked).

Tests: `node --experimental-strip-types src/lab/vis3/vis3int.test.mts` (10), vis3 25, VI 21 + 22, project3d 6; `tsc` 0.

Demo results (180 frames, concurrency 2 under the lock, ~30 min): qc2 `--visual-qa` → ERROR 1 = `RT_AUDIO` (muted render, expected);
HEURISTIC 36 (13 ACCEL + 2 yaw + 1 skate motion tolerances of the play, RT_FORMAT, 18 LOCAL_DROPOUT + 2 LOCAL_BLINK in the player
area: ball / gold jersey trim tiles, rows 15-23); HUMAN 7. floor-flicker 0 bad / 0 blinks; overlay_key_audit 0 hand-overs.
overlay_flicker `auto` (gold): superiority ring ROI 0 blinks / 0 dropouts / 0 jumps; space ROI 1 blink f43-46 (the open pocket is
born under O5, coverage includes his jersey trim); label ROI **gated jump f114 = the space layer vanishes in one frame at the
s0a→s0b split (no cross-fade between shot.vis3 layers: visible pop)** and f165-177 the superiority group re-reads (3v2 ends at
7.5 s, then a short different group fades in/out): both real defects for a reel. Next: fade-out of a vis3 layer at a shot.vis3
change (or keep the previous layer inside the budget) and a minimum hold for superiority groups.
avoidPlayers on the 3v2 still (f135): the label leaves the defender's legs but takes the "push up" branch of labelLayout (no room
below) and lands ~600 px higher, next to the shooter ring: readable, but a discrete branch (inherited from VI labelLayout).
Showroom: `SHOWROOM/S2/B_vis3int/` (mp4, contact, label before/after, f160-179 strip, parity jpg, qc2 report, HELP LATE diff).

## Wave 3 `vis3polish` (branch `lab/vis3polish`, 2026-12-21) — fixes of the wave-2 demo QC defects
All opt-in (absent = byte-identical pixels, proven below). `shot.vis3` gains:
```json
"vis3": {"layers": ["superiority"], "look": {"superiority": "B"}, "deoverlap": true, "avoidPlayers": true,
         "xfade": 0.4, "supHold": true, "nearLabels": true}
```
| Defect (wave 2) | Fix | Files |
|---|---|---|
| (a) POP at 3.8 s: the open-space layer vanished in one frame when `shot.vis3` changed at a cut | `xfade` (s, on the incoming or outgoing shot): layers only in the previous shot fade out, new ones fade in, layers kept with the same look/scale stay at full opacity; **sequential** (out, then in) when the sum would exceed the 2-overlay rule with the live VI layers; other play (real scene cut) = hard switch. VIS3D `fade` prop = opacity multiplier (module `FADE`, like `K`; labels capture `k`/`f` when pushed so two VIS3D instances can co-exist) | `budget.ts vis3XfadeAt`, `VIS3D.tsx`, `t3d/Tactical3D.tsx` |
| (b) superiority FLICKER f165-177: stable track 3v2 → 3v1 (0.4 s) → 3v2, the fade restarted at each change and X5's ring followed the raw tick | `supHold` (true or `{hold, swap}`, default 0.8 s / 0.5 s): min hold before any change, a different group must persist `swap` s to replace a shown one; geometry alpha continuous across group changes, label dims to 35 % (never 0) for 0.3 s; rings drawn from the latest raw group with the HELD label | `hold.ts`, `VIS3D.tsx` |
| (c) no room below → label pushed ~600 px up (labelLayout push-up branch) | `nearLabels`: if the push-down fits, exactly the base result; else a grid search (8 px) inside the safe area, hard = other labels, soft = bodies (2·√px² over the upper 60 % of a body, 0.5·√px² over the whole body; a floor label under shins/feet reads), small fixed left lean (0.2 px/px) to break the exact left/right tie, then a **soft-min** blend (τ 40 px) so the label slides between near-equal slots instead of flipping | `labels.ts deoverlapNear / layoutVis3LabelsNear / labelTorsoOverlap / labelDisplacement` |
| (d) black-frame race in VIGallery, Course3D, AnimLab, ChoreoLab (Probe.useAssets: setLogo + continueRender in one tick) | they now import `lab/stable/useAssetsCommitted` (`as useAssets`; release after the commit). Pixels unchanged (only readiness timing). Not changed: `EXP11`, `Real3D` (wave-2 Lab comps, other owners) and Tactical3D's own `useLogo` (same pattern, production comp) | `lab/vi/VILab3D.tsx`, `course3d/Course3D.tsx`, `t3d/AnimLab.tsx`, `t3d/ChoreoLab.tsx` |

Engine files touched (opt-in / no pixel change): `t3d/Tactical3D.tsx` (shot.vis3 `xfade`, `supHold`, `nearLabels` pass-through;
the single-instance branch is the same JSX through `vis3One`), `course3d/Course3D.tsx`, `t3d/AnimLab.tsx`, `t3d/ChoreoLab.tsx`
(hook import only). `vi/labelLayout.ts` NOT touched (VI unchanged).

**Pixel parity (unflagged)**: bundle before (stash) vs after, `IntegDemo` stills: vis3int props (shot.vis3 without the new flags)
f45 / f116 / f135 and integ3 props (shot.vi only) f45 → md5 identical for all 4, max abs diff 0 (integ3 f45 md5 `c12d56e2…`, the
same as wave 2).

Measure tool: `node --experimental-strip-types scripts/lab/vis3-label-track.mts PROPS.json [OUT.json]` = per-frame superiority
label position, displacement from its (clamped) anchor and frame jump, base vs near, computed with the engine math (no render;
label width estimated). Demo: `python3 -I tools/lab/integ/gen_vis3int_props.py OUT --polish` → `OUT/vis3polish.props.json`.

Tests: `node --experimental-strip-types src/lab/vis3/vis3polish.test.mts` (17) + vis3 25 + vis3int 10 + VI 21/22 + project3d 6; `tsc` 0.

Demo results (one render, 180 f, concurrency 2 under the lock), before = wave-2 mp4: overlay_flicker gold ROI 0,650,700,1050
dropouts 1 → 0, gated jumps 10 → 5 (3 pre-existing f44-49 + f122/123 = the cross-fade itself); ROI 150,650,650,900 dropouts 1 → 0,
gated 7 → 1; max 1-frame gold-coverage drop at the cut (f105-125) 78 % / 90 % → 16 % / 21 %; superiority changes/dips 4/2 → 2/0;
label max displacement 1130 → 10 px, max frame jump 270 → 5 px (engine math, width estimated); qc2 `--visual-qa` HEURISTIC 36 → 35
(visual_qa 20 → 19; the f170-175 superiority dropouts are gone); floor-flicker 0/0. Showroom `SHOWROOM/S2/B_vis3polish/` (mp4,
contact, 3 before/after strips, parity jpg, label track, qc2 reports, README with the table).
Limitations: the near fallback lets a floor label sit under shins/feet (by design) and leans left on an exact tie; its soft-min can
briefly slide a label across a body when two slots swap (walker test: max jump 84 px vs 258 px for the base push-up). The race fix
(d) is proven by the static probe + the wave-2 hook probe (7-9 → 0 ready-while-empty), not by rendering the four galleries.

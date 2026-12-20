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
`VIS3Gallery` can output a random black 3D frame (same issue as the VI 2.0 gallery); re-render those with `VIS3Lab`.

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
- Floor labels are occluded by players' bodies (no de-overlap / avoidPlayers port yet: reuse `vi/labelLayout.ts`).
- HELP LATE: one designated helper per drive (nearest to the drive line at start + 0.5 s); in `switch-b-drive` it picks X1 (fronting the post) although the play calls X4 the late helper.
- TOO DEEP is conservative (closeout slower than pass + 0.5 s) and is suppressed for any VI rotation role.
- Mismatch only on plays with `bodies` (12 plays). Cones/attention use the simulated rig heading, never gaze.
- Phone metric has no player mask: "dims players" is judged by eye.

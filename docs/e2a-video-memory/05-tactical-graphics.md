# 05 — Tactical visualisation and motion graphics

Principles [OWNER]: graphics explain, never decorate. Defender marked before attacker. Max 2 tactical overlays at once
(visual standard) / max 3 (Blind Pig brief). Anchored to players or court, never over titles or subtitles. Red = defence
mistake/denial only; gold = attack; white/cold blue = secondary; coral = late/vulnerable; roll blue `#8EC5F0` = roll/read.

## 1. Catalogue (all [CODE] on the qy77tc lineage; type name in episode `ov3` unless noted)
| Need | Type | Notes |
|---|---|---|
| Offensive path (gold) | `route` (+`consume:true` grows from the player, `label`, `noHead`) | thin, labelled on the floor; appears at 85 % drawn |
| Defensive path / vector (red) | `route` red with `trail`, `deny` (red wedge), `blocked` (red X) | for the deciding defender |
| Player markers | `marker` (attack solid gold ring + glow, defence white segmented ring), `legend` HUD | standard since HORNS V2; `focusKeys` lifts key player |
| Simple ring | `ring` (`size` 0.8 = fine) | legacy; no width param |
| Screens | `screen` (gold panel + bar), `screenTag {player, vs, n, label, plantAt}` | number in gold circle; recap of earlier screen |
| Separation / open space | `separation`, `openSpace`, `openLane {anchor,target}` (Zero Cut), `gapReveal` | gap lights only after the trigger defender moves `dist` |
| Passing lanes / windows | `passLane` (`src`→`dst`, dashed default, `w` width, `travel`, `dstAt`) = dynamic window following real positions | white pass line only while ball in flight |
| Ball / player history | `ballTrail`, `ghostTrail`, `covGhost` | < 1 s |
| Spotlight / pulse | `spot` (halo + beam), `ripple`, `glow` (`hoop:true` lights the rim) | spot counts as highlight in safe-frame QC |
| Floor text | `floorText` (yaw = camera yaw, plate) | |
| **Defensive walls** | `wall` (chain of defenders, draw/rise/opacity, open hole + crack + seeded shatter at the pass crossing via `wallCrossing`) | built for 3-2 zone (18 Nov); ice-white fill ≥ 0.2, grid 0.32 |
| **Zone coverage** | `coverage {scheme, mode full/active/clean, reveal, active, vulnerable, recover, compress, labels}` + `covLink`, `covHull`, `closeout`, `shotWindow` | Dynamic Defensive Coverage: areas computed per frame from real defenders (Voronoi + hulls), can't lead the player; schemes `2-3`, `3-2`, `arrow-131` (`2-3m` only on branch `5436df`); QC `qc-coverage.mts` |
| Old zone grid | `zoneGrid` (zone3d.tsx) | [HISTORIC] 2-3 V1 only |
| **Loaded-leg highlight** | `legLoad` cue (cues3d.tsx) — red highlight on the defender's loaded leg at the teaching moment | Zero Cut TEST (26 Nov). Lesson: X2 actually loaded his RIGHT leg; V2 ring marked the left → **derive the leg from the pose data, never assume** |
| **Hip/pivot rotation** | `pivotArc` cue (cues3d.tsx) — curved arc showing the attacker's rotation/change of direction | Zero Cut TEST |
| Rules graphics | `footRing`, `ballRing`, `handRing`, `area2`, `arc3`, `lane`, `measure`, `paint`, `centerLine`, `rimLine` (rules3d.tsx) | 4 Rules, NBA vs EL |
| Screen-space | pins (`pinV2`, anchored to the posed head, never over another player), `hud` chip, `focus` vignette, `micro` chip ("ILLUSTRATIVE COVERAGE"), `tint`, `letter` A/B/C badges, `countdown`, `clock`, `dof`, stamps, kinetic titles, `scoreboard`, `league`, `vs` | screen3d.tsx / broadcast.tsx / leagues.tsx |

Blinking: the user's "blinking red leg highlight" = `legLoad` (implemented, used once in a test version, not yet a
standard). "Hip-rotation visualisation" = `pivotArc` (same status). "Defensive walls" = `wall` (implemented, used in
Break the 3-2 Zone, published). "Dynamic passing windows" = `passLane`+`travel`/`PassTravel` (implemented). [CODE/OUTPUT]

## 2. Floor Graphics Stability Standard (24 Nov, Arrow Press V2) [OWNER]
Doc `produccion/arrow131-v2-2026-11-24/E2A-FLOOR-GRAPHICS-STABILITY-STANDARD.md`.
One coverage overlay per idea with `activeKeys` cross-fade + `stable:true`; never chain abutting overlays; same frozen
frame + camera = one shot; `fin/fout 0` for same-frame cuts; no marker on an already-active area; **one clean render,
never merge renders**; QC `scripts/qc-floor-flicker.py` on the exported MP4 = 0 blinks in frozen spans.
Root causes found: V1 mixed 3 renders; abutting overlays + same-frame cuts re-faded.

## 3. Synchronisation with narration
Every overlay `from/to` is a narration anchor (unique multi-word phrase); graphics are gated by validator "truth
windows" (IQ02: a graphic may only show while the validator confirms the tactical state). Timed overlay fields `from/to`
are anchors — never reuse them for players (passLane uses `src/dst`).

## 4. QC
`qc-overlays` (counts overlays at once), `qc-tactical3d` (players referenced exist; pin on its own player; safe frame),
`qc-bounds.mts` (text/graphics inside safe bands: titles y ≥ 252, bottom 1500), `qc-coverage.mts`,
`qc-floor-flicker.py`, `qc-text-density.py`.

## 5. Pending improvements [PROPOSAL]
Make `legLoad`/`pivotArc` data-driven from pose (which leg is loaded), standardise them for technique videos;
coverage schemes for box-and-one/1-3-1 half court beyond arrow; floor compass; avoid labels behind legs (BLOB V2 SWITCH?);
`area2` greyish tone fix.

## 6. VISUAL SYSTEM V2 (Triple Impact V2, 2026-12-10) [CODE]
Opt-in `ov3` types in `src/t3d/zonev2.tsx`: `respCells` (Individual Responsibility Map V2 + `merge` = Defensive Coverage Merge V2)
and `driveWindow` (Dynamic Space Compression V2, wedge length = real free distance). Python helpers in
`tactical/episodes/ti/v2/v2_lib.py`: `count_ov` (Formation Counting V2: chain + rings on exactly the 2, then the 3; numbers placed
off players), `mcam` (Mobile-First camera), `droute` (rotation trail), `threat`, `corner_zone`. Rules: surfaces are illustrative
(never % or probability); max 2 overlays at once still applies; old numbers removed when the new count appears.

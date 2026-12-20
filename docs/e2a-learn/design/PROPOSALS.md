# E2A Learn — Design Lab V004 (workstream 06): 12 visual proposals

Status: **LAB / opt-in only. Nothing here is a default and no master was changed.** Every proposal is a typed, deterministic
component or episode transform in `template/src/learn/design/`, switched on per key of `props.design` in the test
compositions `E2ALearnDesign` (1920x1080) and `E2ALearnVertical` (1080x1920) registered in `template/src/Root.tsx`.
With `design: {}` `E2ALearnDesign` renders exactly what `E2ALearn` renders. `E2ALearn.tsx` and every `src/t3d/` file are
untouched (engine components `FocusVignette`, `FreezeFrame` and the existing `split` feature are reused, not edited).

Evidence = before/after stills rendered from COPIES of the real master props (004 Pick and Roll Defensive Coverages,
007 European Spacing, 020 Attacking Closeouts, 038 Transition Defense) + measurements. Stills, contact sheet and clips are in
`/mnt/project-files/E2A_LEARN/V004/DESIGN/` (not in git: they contain master frames). Automatic measurements are not owner
approval; tactical wording in test configs is **REVIEW_REQUIRED (coach)**.

## How to measure legibility (lab rule)
A 1920-wide Learn frame is seen at **390 CSS px wide** inline in a portrait feed (stress case) and **693 px wide** when the phone
is turned (iPhone 14 landscape, letterboxed). `tokens.phonePx(px, 1920, viewport)`. Floor used here: body text ≥ 11 CSS px and
display caps ≥ 14 CSS px at the landscape viewport; the vertical composition is judged at 390 px wide.

| element (before) | comp px | inline 390 | landscape 693 |
|---|---|---|---|
| caption (Anton) | 46 | 9.3 | 16.6 |
| caption sub-line (Inter 700) | 22 | **4.5** | **7.9** |
| key-point text | 34 | 6.9 | 12.3 |
| chapter tag / legend | 22 / 18 | 4.5 / 3.7 | 7.9 / 6.5 |
| progress line height | 6 | **1.2** | 2.2 |

Brand contrast (WCAG): white/navy 16.8:1, gold/navy 7.0:1, **red #E5483A on navy 4.26:1 (fails AA for normal text — used today
for red caption sub-lines)**, light red #FF8F84 on navy 7.6:1 (used by the proposals for error-tone small text only).

---

## Ranking and verdicts

| # | proposal | problem | verdict |
|---|---|---|---|
| 1 | P01 Phone caption | caption sub-line 4.5–7.9 CSS px | **RECOMMENDED** |
| 2 | P04 A/B live comparison | right vs wrong taught sequentially | **RECOMMENDED** |
| 3 | P07 Live gap stat | distance talked about, never shown | **RECOMMENDED** |
| 4 | P05 Chapter rail | position/progress invisible on phone | **RECOMMENDED** |
| 5 | P02 Auto focus spotlight | eye does not find the ringed player | **RECOMMENDED** (strength 0.4) |
| 6 | P06 Key-point card v2 | current point not distinguishable | **RECOMMENDED** |
| 7 | P12 Native 9:16 Learn | 16:9 masters unreadable as Reels | PROMISING |
| 8 | P03 Auto freeze treatment | freezes look like stalls | PROMISING |
| 9 | P08 Playback-state bug | speed changes unannounced | PROMISING |
| 10 | P11 Court look (env) | defenders vs floor contrast | PROMISING (owner decision) |
| 11 | P09 Smart cuts (match vs wipe) | disorienting camera flips | DISCARDED as general rule |
| 12 | P10 Kit contrast preset | assumed low kit/floor contrast | DISCARDED (measured worse) |

---

## P01 — Phone caption — RECOMMENDED
- **Problem**: caption 46 px = 9.3 CSS px inline; its sub-line 22 px = 4.5 / 7.9 px (below the 11 px floor even landscape);
  red sub-lines are 4.26:1 on navy.
- **Component**: `PhoneCaption.tsx` (`fitCaption`, `antonWidth`). Same `caption` items. 68 px display (auto-fit down to 54, 2
  lines only if needed), sub-line Inter 800 32 px, segments separated by " · " alternate white/gold (two ideas read as two),
  red-tone sub-lines in #FF8F84.
- **Enable**: `design.caption = true | {size, minSize, maxWidth, bottom, segments}` (hides LearnLayer captions).
- **Evidence**: stills `P01_004_78.0`, `P01_007_114.0`, `P01_020_109.0` vs `before_*`; caption 13.8 / 24.5 CSS px, sub
  6.5 / **11.6** px (passes landscape). Auto-fit on real captions: 004 46 captions → 65–68 px, 0 two-line; 007 74 → 63–68 px,
  1 two-line; 020 25 → 68 px. Light-red sub 7.6:1 vs 4.26:1.
- **Phone simulation**: `PHONE390_FULLbefore_004_78.0.jpg` vs `PHONE390_FULL_004_78.0.jpg` (full-res frame downscaled to 390 px:
  the after sub-line is readable, the before one is not); `PHONE693_*` for landscape.
- **Cost**: caption box ~45 % larger area (still bottom band only; clear of legend and bug in all stills).

## P02 — Auto focus spotlight — RECOMMENDED (default strength 0.4)
- **Problem**: the key player is marked by a small gold 3D ring; in the wide shot the brightest area is usually elsewhere
  (measured focus/surround luminance ratio < 1 in 004).
- **Component**: `FocusSpotlight.tsx` + `pure.spotTarget` + `clock.ts` (re-derives the engine camera to project the player).
  Target = the shot's own `ring` overlay, **only when exactly one ring is live** (2+ rings = group idea → no spotlight).
  Reuses engine `FocusVignette`. Adds no shape on the floor (outside the 2-overlay budget).
- **Enable**: `design.spotlight = true | {strength, radiusK, pulseOnly, minDur, manual}`.
- **Evidence** (`contrast_stills.py --spot`, luminance of a disc on the player / annulus 1.5–3.5 body heights):
  004 0.94 → 1.36 (v1: 0.5, r 1.7) → 3.27 (v2: 0.55, r 1.0); 007 1.43 → 1.95 → 3.78; 020 1.36 → 1.93 → 4.60. v2 darkened the
  surrounding floor −72 %, too much for reading the other 9 players → default lowered to **0.4** (stills `P02final_*`):
  004 **2.21**, 007 **2.86**, 020 **3.14** with the surrounding floor −50…−57 % (tune `strength` 0.3 for a lighter touch).
  Active 27–37 % of runtime (004 27 %, 007 35 %, 020 37 %, 038 31 %).
- **Risk**: when the narration talks about a different player than the ring → the spotlight misleads. Keep ring discipline.

## P03 — Auto freeze-frame treatment — PROMISING
- **Problem**: Learn freezes play time constantly but tells the viewer only in 9 engine `freeze` items across all 60 masters.
  Measured (freezes ≥ 0.8 s, including the 0.03x "crawl" Learn uses as a freeze): 004 28 windows / 167 s in 24 shots;
  007 13 / 80 s; 020 21 / 88 s; 038 11 / 66 s; manual freeze items in those 4 masters: 0, 0, 0, 1.
- **Component**: `FreezeTreatment.tsx` + `pure.freezeWindows/activeFreeze/freezeFilter`. Desaturate (0.55) + darken (0.9) the 3D
  only, engine `FreezeFrame` brackets + "FREEZE", 0.18 s white shutter flash; relaxes to 40 % after 3 s (020 has a 21.7 s
  board freeze); skipped if the shot has a manual `freeze` item or a Learn badge already says FREEZE.
- **Enable**: `design.freeze = true | {minDur, saturate, brightness, label, flash}`.
- **Evidence**: `P03_004_32.0`, `P03_020_122.5`, `P03_007_180.5`. **Why only promising**: the desaturated warm floor reads
  "washed" rather than "paused" in some stills; needs an owner taste call and a clip review (flash timing).

## P04 — A/B live comparison — RECOMMENDED
- **Problem**: mistake and correct version are 6–10 s apart (sequential), 2D `diagram` panels compare but lose the 3D picture.
- **Component**: `transforms.splitShots` (engine `split` with `dir:'h'`, brand seam, camera ×1.35 for half-width views,
  **strips 2D pins**: the engine projects pins with the full-frame camera, so in a split they land on the wrong half — seen in
  the first test, `P04_004_142.0`, "LATE" pin over view B) + `ABCompare.tsx` (A/B plates, gold seam "SAME MOMENT", verdict).
- **Enable**: `design.split = [{shot, play, ratio, distK}]`, `design.ab = [{from, to, left, right, verdict, verdictAt}]`,
  `design.hide = ['badge','tag','caption']` for the section.
- **Evidence**: `P04v2_004_142.0` / `144.5`: hedge-late (A, red) vs hedge-good (B, gold) on one clock; 6 s clip
  `P04_ab_after.mp4` vs `P04_ab_before.mp4`. Both views keep all 10 players in frame. Labels 48 px (17 CSS px landscape).
- **Needs**: the two plays must share the start (same remap); verdict text "RECOVER BEFORE THE ROLL PASS" = REVIEW_REQUIRED (coach).

## P05 — Chapter rail — RECOMMENDED
- **Problem**: the chapter tag is on screen 89–95 % of the time (004 399 / 418 s) but only names the chapter; position in the
  lesson lives in a 6 px bottom line (1.2 CSS px inline) and progress within the chapter nowhere.
- **Component**: `ChapterRail.tsx` (`chapterSpans`). Number + title Anton 34 px (12.3 CSS px landscape) + "n/total" + segment bar
  12 px (2× the progress line) filling with the current chapter. Replaces `tag` + `progress`.
- **Enable**: `design.chapterRail = true | {left, top, segW, segH, titleSize}`.
- **Evidence**: `P05_004_70.0`, `P05_038_60.0`. Occupies the same corner as the tag (+70 px height).

## P06 — Key-point card v2 — RECOMMENDED
- **Problem**: up to 6 items with equal weight (004 "What decides the coverage"); 34 px = 6.9 CSS px inline.
- **Component**: `KeyCard.tsx`: Anton heading, numbered rows, current row bold white with a gold number, previous rows 62 % + check,
  "k/n" counter, 40 px (14.4 CSS px landscape).
- **Enable**: `design.keyCard = true | {width, size}`.
- **Evidence**: `P06v2_004_46.8`, `P06_020_53.0`, `P06_038_92.5`. Cost: card 600 px wide vs 520 (+15 % court occlusion on the
  side it sits).

## P07 — Live gap stat — RECOMMENDED
- **Problem**: narration says "late recovery", "stays below the screen", "space in front of the big" without a number.
- **Component**: `LiveGap.tsx` (`gapAt`): floor distance between two players **measured from the play tracks at the current play
  time** (freezes/slows with the edit), bar 0..maxM, optional `redAbove` (red only for a defensive error), caption
  "MEASURED FROM THE PLAY · FLOOR DISTANCE". Not a floor overlay.
- **Enable**: `design.liveGap = [{from, to, a, b, label, maxM, redAbove, corner}]`.
- **Evidence**: 004 hedge-late: 1.7 m at 140.5 s (gold) → 5.6 m "TOO FAR" at 142.0 s; hedge-good at the same play time 0.8 m
  (unit test). 92 px number = 18.7 / 33 CSS px. Clip `P07_gap_after.mp4`.
- **Needs**: thresholds (`redAbove: 4.5`) are an editorial choice → REVIEW_REQUIRED (coach). Engine `defSep` (3D) exists for
  on-floor distance; this is the 2D broadcast-chip alternative (no floor clutter).

## P08 — Playback-state bug — PROMISING
- **Problem**: 004 is 36 % frozen, 40 % slow motion, 24 % real time (2 Hz sampling, remap slope); only 3 badges say so
  (007: 8, 020: 9, 038: 6, many "REPLAY"/"GAME SPEED").
- **Component**: `PlaybackBug.tsx` (`stateOf`, `stableState`: majority over ±0.25 s to avoid flicker on ease ramps). Pill
  bottom-centre: SLOW MOTION / FREEZE / REWIND / FAST FORWARD; hidden at real time.
- **Enable**: `design.playback = true`.
- **Evidence**: `P08_004_62.3` (crawl reads FREEZE, agreeing with the hand-placed badge), `P08_020_104.5`.
  **Why only promising**: duplicates hand-placed badges where they exist (visible in `PACK_after.mp4`: pill FREEZE + badge FREEZE); adopt only together with a rule "no state badges".

## P09 — Smart cuts: match cut vs brand wipe — DISCARDED as a general rule
- **Hypothesis**: hard cuts between camera rigs flip orientation. `CutWipe.tsx` classifies every boundary from the engine
  cameras (angle ≥ 35° or target move ≥ 10 m = jump → 0.36 s navy/gold diagonal wipe, full cover ≥ 2 frames at the cut).
- **Measured**: 004 0 jumps / 61 cuts, 007 0 / 65, 020 0 / 30, 038 2 / 67 (live → replay and → chapter card). Learn cameras
  are already consistent (basket-up, yaw 0), so the problem barely exists. Keep `CutWipe` only as an optional **replay
  stinger** (`P09_038_349.1`).

## P10 — Kit contrast preset — DISCARDED (measured worse)
- **Hypothesis**: navy defenders (#0E2147) on the cinema floor lack contrast. `transforms.applyKits` (`play.kitById`, presets
  `contrast` steel-blue defence, `goldD` gold defence).
- **Measured** (`contrast_stills.py`, torso vs surrounding floor; O vs X torso): 004 defence/floor 1.53 → 1.36 (contrast) / 1.51
  (goldD), attack vs defence 3.17 → 2.20 / 2.15; 038 1.49 → 1.10 / 1.13, 1.52 → 1.07 / 1.14. Gold defence also collides with
  gold overlays. **The current IQ kits are the best of those tested — keep them.**

## P11 — Court look (env) — PROMISING, owner decision
- `transforms.applyEnv` (existing engine looks). 004 @ 63 s, defence/floor | attack/floor | attack vs defence:
  cinema (standard) 1.53 | 1.54 | 3.17; arena 1.95 | 1.61 | 2.98; academy 1.73 | 1.57 | 3.29; practice 1.45 | 1.49 | 3.06.
- Arena lifts defender/floor contrast +27 %, academy is the best balance. The Visual Standard v1 fixes `env: cinema`
  (owner rule), so this is evidence for the owner, not a change. Stills `P11*_004_63.0`.

## P12 — Native 9:16 Learn — PROMISING
- **Problem**: a 16:9 master cut down for Reels shows players at 26 CSS px and captions at 9 px.
- **Component**: `E2ALearnVertical` composition + `transforms.adaptTo916` (fov ×1.3 ≤ 50°, then per camera key a binary search on
  distance so every player that was visible in the 16:9 frame fits the IG/TikTok safe box 5/12/16/26 %; follow rigs scaled; splits
  dropped) + `Vertical.tsx` (title band with the 2026 logo, full-height chapter cards) + P01/P05/P06/P08 in vertical layout.
- **Evidence**: safe-box fit on all camera keys: 004 144/144, 007 134/134, 020 75/79 (4 keys cannot fit within 3× distance);
  median player height 129 → 96 px but on a 1080-wide frame: **26.2 → 34.7 CSS px** at 390 px wide (+32 %); 63 s; 19.1 → 27.4 at
  32 s. Caption 27.4 CSS px. Stills `P12_*`, clip `P12_vertical.mp4`.
- **Why only promising**: the court fills only the middle ~45 % of the height (half-court is wider than deep); intro, table,
  diagram and summary cards have no vertical version yet; pins still use engine portrait placement (`FreezeFrame` brackets overlap
  the rail).

---

## Tools (all in `template/src/learn/design/tools/`)
- `stills_design.mts jobs.json` — one bundle, per-job `comp` + `design` (run under `flock /tmp/e2a_render.lock`,
  `PUBLIC_DIR=/home/user/e2a-tiktok-media/template/public`).
- `measure_design.mts <props dir> 004,007,...` — freeze windows, playback seconds, spotlight share, cut classes, 9:16 fit, caption fit,
  phone px, contrast ratios (JSON).
- `player_points.mts props t [W H]` (+`VERTICAL=1`) and `contrast_stills.py points still [--spot ID]` — measured contrast/focus.
- `contact_sheet.py spec out` — labelled before/after sheet.
- `design.test.mts` — 9 unit tests (`npx tsx --test src/learn/design/tools/design.test.mts`; real-props tests skip without the cache).

See `ADOPT.md` for the pipeline guide of the top picks.

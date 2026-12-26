# Graphics Engine V3.0 — state

## FINAL NUMBERS (04:30 UTC 24 Dec) — for the report

V3.0 is a **candidate, not approved**. V2.1 (`b48dbcb`) stays the stable version. Nothing merged into other branches, nothing published, 0 EUR, no voice credits.

**Rubric of 100 (V3_RUBRIC.md, subjective, by this thread):** V2.1 62.5 → V3 68.5. The reel thread's draft says 65 → 74. Its blind test (3 reviewers, 10 shuffled
pairs of reel frames, no labels) picked V3 27 of 30 times. Both opinions and their mean go in the report.

**Measured (bench_v3 + ball/lab.py, bench plays + three reel plays):** planted foot drift 2.52 → 0.40 cm; hops with no foot down 13 → 4; bodies overlapping 21 → 2 frames;
skims 0 → 0; ball errors 0 → 0; hand jump at the lob catch 8.4 → 2.9 m/s; thumb/finger inside the ball 118–138 → 0–1 frames; wrist before the dunk 53 → 22°;
layup speed kept in the air 0 → 2.4 m/s. **Worse:** feet very close 5 → 24 frames (inside play, new v3 timing). **Unchanged:** defence behaviour.
Tests: 245 passed, 5 failed (all among the 13 documented reds of STATUS_V21 §3).

**Films (this cloud machine, 4 cores, no GPU, 1080x1920, PRODUCTION tier, measured from the exporter reports):**

| film | frames | minutes | s/frame | size |
|---|---|---|---|---|
| comparison, V2.1 side | 1240 | 46.8 | 2.26 | 74 MB side, final film 37 MB |
| comparison, V3 side (first drawing) | 1240 | 50.4 | 2.44 | 76 MB side |
| comparison, V3 side redrawn on the look v3 of 1203f6e (`--keep`: only the 11 shots the look changed) | 786 | 36.7 | 2.8 incl. waits | final film 36.9 MB |
| comparison, face shot again with muscle 0 | 60 | 4.2 | | |
| showcase V3 (look v3 of 1203f6e) | 1182 | 45.6 | 2.31 (1.4–2.9) | 72.9 MB, -14.1 LUFS, TP -1.5 |
| showcase: portraits muscle 0 + matte cloth on navy close shots (`--keep`, only those shots) | ≈500 | 21.1 | ≈2.5 incl. waits | final 72.7 MB, -14.1 LUFS, TP -1.5 |
| 12 stills + 6 V3 portraits (one frame each) | 18 | ≈5 | | |

Cost of a 40 s film (1200 frames) on this machine: PRODUCTION ≈ 45–50 min (here; 1.6–1.8 s/frame on a quiet machine = 32–36 min);
ULTRA (`--profile ULTRA`, px 1.5 + motion blur on hero shots) ≈ 2–2.6× PRODUCTION (2.9–4.0 s/frame px 1.5; 3.2–4.0 s/frame ULTRA tier) ≈ 65–110 min;
PREVIEW (half size, DEVELOPMENT tier) ≈ 10 min (the reel thread's figure for its reel; not timed by this thread).
Machine use: one render at a time through the lock, 4 cores busy (load 3.4–4.4) for the whole drawing.

**What is reusable:** bench_v3.py (one tool, all judges); legroom/swingfold/plant chain in bodies.py; catch ride and fingers out of the ball; dunk/guide wrists;
faces (teeth, lips, gaze, beards, noses); lighting A–F as styles; render profiles PREVIEW/PRODUCTION/ULTRA in one word; `upgrade.py --look v3` (any edit to V3);
v3_compare.py / v3_showcase.py / v3_stills.py (films from any two body folders and bundles).

**What is still bad (open):** defence (closeouts, beaten man, idle men) is unchanged; feet very close on the v3 inside play; O1's long first step round the
screen; shader detail (folds, muscle, motion blur) does not read at phone size when players are small. Nobody has watched V3 in motion on a phone, and no coach has.
Matte cloth for dark kits (reel thread, fa5a54b) is in the showcase close shots and the stills, not in the comparison.
Fault of V3 found and fixed tonight: the muscle relief broke the front of the shoulder into lit facets in portraits. The delivered face shots are drawn with `muscle 0`; the engine fix is ARMPIT in skin.ts (reel thread, 2e059c6).

**Delivery copies:** the project storage adds a `uuid` manifest box to every MP4/JPG, so the raw sha256 never matches. Every copy was checked on decoded video and
audio (md5 of the frames) or on pixels, after 10 s.

## FROZEN V3 (00:30 UTC 24 Dec, commit 3c45fd8) — candidate, not yet stable
After this only fixes. Contains rounds 1–3 of the four lines + films tools + the reel thread up to d37e5f6 (floor, pro basket, sleeves,
--px 1.5, plant.py rewrite with skims/whips judges, finishes with mass: flight.py, layup in stride, v3 plays template/tactical/plays/v3).

| figure (bench_v3) | V2.1 bench | V3 frozen | V2.1 reel (cut/three/inside) | V3 frozen (v3 plays for cut/inside) |
|---|---|---|---|---|
| planted foot drift, worst (cm) | 2.52 | 0.40 | 1.38 | 0.40 |
| hops without a foot down | 5 | 2 | 8 | 2 |
| judge alerts | 7 | 4 | 11 | 3 |
| bodies overlapping (frames) | 5 | 1 | 16 | 1 |
| feet skimming the floor fast (skims) / whips | 0 / 0 | 0 / 0 | 0 / 2 | 0 / 2 |
| ball errors (validated against the play file baked) | 0 | 0 | 0 | 0 |
| bone pops | 12 | 11 | 15 | 11 |
| feet closer than 1.55 radii (frames) | 10 | 10 | 5 | 24 (X3 11 frames in inside, from the new timing of the v3 play: OPEN) |
| layup: speed kept in the air (reel thread, flight.py) | 1.3 → 0 m/s | 2.4 m/s, 1.4 m travel | | |

Hands (round 2, default on): catch hand jump cut 6.84 → 3.98, inside lob 8.41 → 2.88, spain-dunk 6.06 → 4.04; thumbs/fingertips > 1 cm
inside the ball 118–138 frames → 0–1; layup free-hand wrist 68–74° → 20–21°; dunk wrist 52.8° → 22.1°.
Faces (default on in `semi`): teeth, lips, eye glint, gaze (O1 looks at his man 25 % → 60 % of the hook), beards in shade, warmer light skins, noses.

Round 3 (all built and measured, all FAILED the owner's test "a stranger picks V3 in two seconds at 360 px wide", so all are OFF by default):
- `whiteFolds` kit (folds 2.5× deeper, shade in valleys; whiter-grey albedo 0.78 discarded: white-vs-floor greyscale contrast fell 2–3.4)
- `RELIEF.k = 6` in skin.ts: 21 muscle/tendon shapes on arms and legs, load-driven; right at 1080 px, invisible at 360 px (a calf is 3–5 px)
- `--tier ULTRA_ADAPT`: 4–8 sub-frames and shutter from measured screen motion (no copies on fast camera turns); 2.6–5.2 s/frame
- `GEV2_ARMSWING=1`: arms swing against legs (arm_phase reel 0.38–0.51 → 0.67–0.68), head level; shows in motion strips, not in stills

Tests (17 files of the engine, frozen bodies): 245 passed, 5 failed — all five are among the 13 documented reds of STATUS_V21 §3; none new, none edited.


Branch `claude/project-thread-b1vo7c` (media repo). Base = V2.1 `b48dbcb` (tag `gev3-base` locally; V2.1 bodies reproduce byte for byte).
Also contains the reel thread's branch up to `074839a` (zone212, reads.py, follow.py). Nothing merged into other branches, nothing published.

## Handover 1 (21:50 UTC, integration `b1b6b4f`)
Four lines worked in parallel worktrees (motion, hands, players, light), merged without conflicts. Measured with one tool:
`python3 tools/gev2/bench_v3.py <V2.1 bodies> <V3 bodies>` (judges slide.py, behaviour.py, ball/validate.py).

| figure | V2.1 bench (iso, spain-dunk, rotation) | V3 | V2.1 reel (z212 cut/three/inside) | V3 |
|---|---|---|---|---|
| planted foot drift, worst (cm) | 2.52 | 0.88 | 1.38 | 1.16 |
| hops / floats without a foot on the floor | 5 + 1 | 0 | 8 + 3 | 0 |
| judge alerts | 7 | 1 (ball clip X5, old) | 11 | 0 |
| foot slides > 2 cm | 1 | 0 | 0 | 0 |
| ball errors | 0 | 0 | 0 | 0 |
| bodies overlapping (frames) | 5 | 5 | 16 | 16 (O2/X1 thigh at 7.97 s still open) |
| crossed feet | 10 | 10 | 5 | 6 (+1) |

Hands (`python3 tools/gev2/ball/lab.py phases`, new): wrist before the dunk 52.8° → 22.1° (V2 35°); wrist before the shot iso 46.4 → 41.8°,
rotation 39.3 → 29.3°; one-frame hand jump at a catch, rotation 4.15 → 2.90, hammer 4.20 → 2.76 (spain-dunk lob unchanged 6.06: open).
Players (shader level, `semi` finish): dark closed beards keep form in shade (median L* +7–8), light skins #2 #7 #10 warmer (sat +0.06),
less oil on dark skin, own nose per character, gaze no longer a chorus (frames where ≥ 8 of 10 look at the ball: 34–43 % → 8–21 %).
Light: owner's proposals A–F as styles (`LIGHTING` in styles.ts: A broadcastV3, B cinematic3d, C socialV21, D hyperrealV3, E tacticalV21,
F hybridV3 = chosen balance; team contrast on a phone dE 14.5 → 17.5); opt-in `--tier ULTRA` = 5 sub-frame motion blur sharing shadows/mirror/AO,
1.2–2.2× PRODUCTION (≈4–7 s/frame at 1080x1920 on this busy machine). No existing style, light or tier default changed.

Tests: no test newly red; four of the 13 documented reds are now green (guard: defence of iso, rotation, hammer; tired defence) — no test edited.

### What is NOT better yet (honest)
- At bench/phone size the motion fixes are a few cm: in the bench sheet `evidence/ab_int1.jpg` V2.1 and V3 look almost the same except the
  dunk hands. The difference shows in close shots of feet and hands.
- Defence behaviour (beaten man plants the outside foot, closeouts, idle men, screeners brace) unchanged. O1's long lunge round the first
  screen (reel 7.4–7.9 s), O2/X1 thigh touch 7.97 s, palm slide after catch, layup/finger roll, lips/teeth, shoulder correctives: open.
- Cost: motion/hands add < 2 s per play bake; shader changes not measurable on this loaded machine.

### Switches back to V2.1
`GEV2_PLANT=0` (feet), dunk.py `EASE=0`, shotform `GUIDE_EASE=0` + `GUIDE_OUT=0.42`, handpose `GIVE=0`, skin `SKIN.semi.warm/zones=0`,
`BEARD_DARK=0`, `GAZE.spread=0`, cast `nose [0,0,0]`. Styles A/D/F and ULTRA only when asked for.

### Rebuild
```
python3 tools/gev2/bodies.py gev2-z212-cut gev2-z212-three gev2-z212-inside --out <dir> --jobs 3     # ≈ 3.5 min for six plays
cd template && GEV2_ATHLETES=/none GEV2_ANIM=<dir> GEV2_SEQ=/none scripts/gev2-bundle.sh <bundle>
```
Experiment logs: `EXPERIMENT_LOG_V3_{MOTION,HANDS,PLAYERS,LIGHT}.md` (51 rows so far).
Next (round 2, until 00:20 UTC): reel-specific motion (lunge, thigh touch, back leg after the push, beaten defender), lob/layup hands,
close-up face (lips, teeth), player/floor contrast in the wide reel views, ULTRA on a quiet machine.

# E2A Graphics Engine V3 · experiment log, line "light" (lighting, arena, render profiles)

Night 23→24 Dec 2026. Branch `gev3-light`. Base 809b8b6. All pictures were rendered on the build machine (`/tmp/gev3/light/`), looked at, and can be made again
with the commands at the end. Times are from `gev2-export.mjs` ("s/frame" of a 10-frame segment, browser start included) and from `flick.sh`; the machine
was shared by five workers, so the same job measured 2.07 and 4.13 s/frame within ten minutes: only ratios of runs taken back to back mean something.

## The owner's six lighting proposals (section 23) as styles

| proposal | style | new? | what it is |
|---|---|---|---|
| A Professional Broadcast | `broadcastV3` | new | the gameHall house with the televised light (`broadcastV3` light = arenaBroadcast with the crowd 1.35 → 1.0), neutral grade, satin floor |
| B Premium Cinematic | `cinematic3d` | existing (V2 FINAL B) | dark house, one warm key, haze, smoked oak |
| C E2A Signature | `socialV21` | existing (V2.1) | warm key, gold/cool rims, navy paint, gameHall |
| D Hyperreal Arena | `hyperrealV3` | new | two banks of house lamps (same colour), no rims, no lens card, AgX tone curve |
| E Tactical Pro | `tacticalV21` | existing (V2.1) | soft even banks, matt floor, teachingHall |
| F Hybrid | `hybridV3` | new | C's court, house and warmth + E's even floor (pool keeps 50 %) and overlay palette + D's overhead second bank; paint one step lighter (#154571) |

`styles.ts` exports `LIGHTING = {A..F: styleName}`. No existing style, light or grade changed value.

Comparison (same play gev2-iso, same camera, frame 56 of the bench edit; and the dunk hero shot, frame 27 of its shot), PRODUCTION, `legibility.py frame` against one mask:

| scene | style | O dE | X dE | worst | ball dE | phone (dim45) min team dE | meanL | floorL | crushed % |
|---|---|---|---|---|---|---|---|---|---|
| iso | V2.1 signatureV2 | 17.5 | 35.2 | 5.8 | 28.4 | 14.5 | 33.5 | 60.0 | 0.47 |
| iso | A | 19.4 | 34.8 | 4.2 | 39.1 | 15.4 | 41.0 | 72.0 | 0.02 |
| iso | B | 58.8 | 19.7 | 16.1 | 20.5 | 13.7 | 21.6 | 35.7 | 0.15 |
| iso | C | 19.6 | 33.6 | 5.3 | 32.4 | 16.2 | 34.4 | 59.6 | 0.00 |
| iso | D | 19.3 | 23.6 | 5.2 | 38.2 | 14.4 | 40.3 | 69.2 | 0.18 |
| iso | E | 23.0 | 40.4 | 9.0 | 42.9 | 17.5 | 36.4 | 61.7 | 0.01 |
| iso | **F** | 21.9 | 33.4 | 6.5 | 35.2 | 17.5 | 36.1 | 64.4 | 0.00 |
| dunk | V2.1 signatureV2 | 22.2 | 25.8 | 16.6 | 36.0 | 15.0 | 23.2 | 35.8 | 0.58 |
| dunk | A | 24.5 | 35.2 | 12.4 | 42.3 | 18.1 | 30.4 | 50.3 | 0.01 |
| dunk | B | 70.3 | 45.2 | 27.5 | 49.3 | 34.2 | 17.2 | 20.4 | 0.30 |
| dunk | C | 22.6 | 26.6 | 15.1 | 36.9 | 17.2 | 26.5 | 40.3 | 0.02 |
| dunk | D | 29.9 | 23.7 | 11.9 | 34.3 | 18.1 | 31.8 | 52.6 | 0.69 |
| dunk | E | 26.3 | 32.3 | 12.5 | 55.0 | 20.3 | 30.9 | 49.3 | 0.01 |
| dunk | **F** | 23.7 | 27.0 | 15.7 | 35.3 | 17.8 | 26.8 | 44.3 | 0.17 |

B wears other kits (whiteGold / cobalt), so its team numbers are not comparable. Why F: E is the clearest but loses the identity (pale, no warmth); B and D are the
most "dramatic"/"real" but B hides the house and D washes the paint (white kit on bright maple: X dE 23.6); F keeps C's identity and is better than C on the phone
(min team dE 17.5 vs 16.2 iso, 17.8 vs 17.2 dunk) and on navy-on-paint (O dE 21.9 vs 19.6). Balance, not drama.

## Experiments

| id | what it tries to improve | parameters | compared against | result observed | cost | problems | decision | picture |
|---|---|---|---|---|---|---|---|---|
| L3-01 | A Broadcast as a style | gameHall, arenaBroadcast, grade broadcast (sat 1.03, neutral), exposure 1.04 | C, V2.1, same frame | readable, natural, but crowd bright and competes; floorL 75.9 | = PRODUCTION | crowd too loud | changed → L3-02 | /tmp/gev3/light/sheet_iso.jpg |
| L3-02 | A: quieter crowd, lower exposure | light `broadcastV3` crowd 1.0, exposure 0.84 | L3-01 | crowd one step back; floorL 75.9 → 72.0 (exposure moves floorL little) | = | still the brightest look | kept | evidence/sheet_final.jpg |
| L3-03 | D Hyperreal | two overhead banks k 2.6/1.6, shadow 0.04/0.05, no rims, front 0.06, AgX, exposure 1.05 | C | plausible, but milky: floorL 72 | = | white kit on maple X dE 22 | changed → L3-04 | sheet_iso.jpg |
| L3-04 | D: exposure 0.82, contrast 1.08 | grade only | L3-03 | floorL 69.2, O dE 19.3 | = | still flat paint | kept | sheet_final.jpg |
| L3-05 | D: less environment/hemi fill | env k 1.0→0.8, hemi 0.55→0.38, pool min 0.5→0.4 | L3-04 | iso O dE 19.3→17.0 (worse), drive 18.7→19.7 | = | mixed | discarded (reverted) | /tmp/gev3/light/cmp4/ |
| L3-06 | F Hybrid | socialV21 court, light hybridV3 (pool min 0.5, second bank 1.25, rims 2.1/2.0), grade hybridV3, tactical palette | C, E | ≈ C with more even floor | = | drive navy on paint O dE 13.9 | changed → L3-07 | sheet_iso.jpg |
| L3-07 | F: paint one step lighter | key/circle #0C3D6D → #154571 | L3-06 | O dE iso 20.7→21.9, drive 13.9→15.0, dunk = | = | – | kept | sheet_final.jpg |
| L3-08 | E07 crowd: more blur outside the court in close shots | `standsClose` 1 / 1.8 / 3 (blur ×, ramps 12→6 m camera distance) | each other, iso F full size | identical pictures (Laplacian var 14.98 / 14.98 / 15.10): the lens blur of the style already covers the stands in every bench shot | 0 | no effect to measure | discarded (code removed) | evidence/standsClose_1_1.8_3.jpg |
| L3-09 | ULTRA motion blur, shared passes | 5 sub, shutter 0.5, MSAA 4, shadows every sub, mirror + AO once | PRODUCTION | blur on feet/ball/hands; warm frame 13.4 s vs 3.5 s (one-off stills) | ×3.9 | – | changed → L3-10/11 | evidence/ultra_variants_crop.jpg |
| L3-10 | ULTRA: share the shadow maps too | shadows drawn for the first sub-frame only | L3-09 | same picture by eye; 8.8 s (one-off) | ×2.5 | shadow of a sub-frame 1/60 s old | kept | ultra_variants_crop.jpg |
| L3-11 | ULTRA: no MSAA (the 5 jittered sub-frames anti-alias) | msaa 0 | L3-10 | same edges by eye | see L3-13 | – | kept | mb55.jpg (us50 vs um50) |
| L3-12 | ULTRA: shutter | 0.5 vs 0.35 | each other, frame 55 | at 0.5 the head and number of a sprinting player show copies (5 samples); at 0.35 ball, feet and hands readable, no copies seen | = | less blur | 0.35 kept | evidence/mb55.jpg |
| L3-13 | ULTRA cost, back to back with PRODUCTION | bench frames 50-59, 2 alternated runs; tactical still clip (flick.sh) | PRODUCTION | run 1: 4.13 → 4.98 s/frame (×1.21); run 2: 2.07 → 3.82 (×1.85); wide tactical clip 3.33 → 7.16 (×2.15) | ×1.2–2.2 | machine noise ±50 % | kept as opt-in | evidence/mb_final.jpg |
| L3-14 | ULTRA 4 sub-frames | sub 4, msaa 0 | L3-11 | one-off 9.0 s (noise larger than any saving) | – | not measurable here | discarded | /tmp/gev3/light/ultra/ |
| L3-15 | floor flicker, F and ULTRA | flick.sh tactical, gev2-spain, 30 frames | socialV21 PRODUCTION | blinking mean 0.336 % (C) / 0.330 % (F) / 0.320 % (F ULTRA), all-the-time 0.0002 / 0 / 0 %, all PASS | – | – | no change needed | /tmp/gev3/light/flick/ |
| L3-16 | contact of shoes with the floor | full-size crop, PRODUCTION frame 55 | – | planted shoe has the V2.1 analytic contact line and soft shadow, lifted shoe none; reads as standing | – | navy shoe on navy paint: contact shadow faint | no change | /tmp/gev3/light/feet.jpg |

## ULTRA tier (`--tier ULTRA`, opt-in)
5 jittered sub-frames over a 126° shutter (0.35 of the frame). Every sub-frame draws only the HDR beauty; shadow maps and the floor mirror come from the first
sub-frame, AO runs once on the mean of the five with the depth of the middle one (it is drawn last, its pose stays). No MSAA. Cost on this machine: 3.8–5.0 s/frame
on the bench iso shot (target ≈ 4 s met in one of two runs), 7.2 s/frame on a wide tactical clip, 1.2–2.2 × PRODUCTION. CINEMATIC_GL (12 sub-frames, nothing shared)
took 65 s for its first frame in the same session. Limits: AO and shadows of the moving limbs belong to one moment (no AO streak); 5 samples cannot hide copies at a 180° shutter.

## Commands
```
cd template && GEV2_ATHLETES=/none GEV2_ANIM=/tmp/gev2/base GEV2_SEQ=/none scripts/gev2-bundle.sh /tmp/gev3/light/bundle3
python3 tools/gev2/pieces/bench21.py --style after --out /tmp/gev3/light/bench.json        # shots[0] = iso (frame 56), shots[4] = dunk (frame 27); "style" replaced per job
../tools/gev2/lock.sh node scripts/gev2-stills.mjs jobs.json                                 # comp Gev2Still, scale 0.5
python3 tools/gev2/legibility.py frame iso_F.jpg --mask iso_mask.png --json leg.json      # mask = same spec, "debug": "mask", kits maskO / maskX
node scripts/gev2-export.mjs edit_ultra.json x.mp4 --preset reel --serve <bundle> --range 50-59 --frames <dir>   # edit "tier": "ULTRA"
bash tools/gev2/flick.sh hybridV3 tactical <bundle with gev2-spain> <out>
```

## Round 2 (reel `edit_v001_final.json`, 37 s, white attack O / navy zone X; V3 round-1 bodies `/tmp/gev3/int1`)
The reel uses `socialV21` on hero shots (0-2, 4, 7, 10-14) and `tacticalV21` on the wide tactical shots (3, 5, 6, 8, 9; players 8.9-10.6 % of the picture height,
measured on the mask). Frames = Gev2Still of the reel shot at its local frame (no titles), scale 0.5, PRODUCTION: wide = shot 9 f45 (film 26.1 s), close = shot 7 f30
(film 22.4 s), hook = shot 0 f30 (film 1.0 s); extra wide frames shot 3 f120 (film 10.1 s) and shot 6 f30 (film 20.2 s). Judge: `legibility.py frame` (O = white kit,
X = navy kit); "phone min" = the weaker team's dE at 45 % brightness. Scratch and scripts: `/tmp/gev3/light2/` (`scripts/mk.py`, `scripts/leg.py`).

| frame | style | O dE | X dE | X worst | ball dE | grey O | phone min |
|---|---|---|---|---|---|---|---|
| wide s9 | reel tacticalV21 | 32.6 | 48.2 | 25.3 | 30.4 | 16.7 | 24.8 |
| wide s9 | F hybridV3 | 28.1 | 52.1 | 25.7 | 28.1 | 12.6 | 21.3 |
| wide s9 | **tacticalV3** | 36.9 | 45.5 | 28.2 | 27.6 | 23.9 | **28.1** |
| wide s3 | reel tacticalV21 | 39.4 | 28.1 | 14.1 | 29.0 | 20.1 | 21.7 |
| wide s3 | F | 34.3 | 30.7 | 13.8 | 29.7 | 18.1 | 24.2 |
| wide s3 | **tacticalV3** | 43.4 | 31.4 | 13.1 | 24.1 | 25.7 | **24.2** |
| wide s6 | reel tacticalV21 | 30.8 | 43.7 | 27.9 | 30.8 | 14.9 | 23.6 |
| wide s6 | F | 27.5 | 39.8 | 25.9 | 26.0 | 5.5 | 20.4 |
| wide s6 | **tacticalV3** | 36.4 | 43.3 | 30.9 | 27.0 | 22.1 | **27.9** |
| close s7 | reel socialV21 | 66.0 | 11.8 | 9.3 | 43.5 | 63.9 | 8.2 |
| close s7 | F | 66.3 | 14.0 | 9.5 | 43.6 | 64.8 | 9.4 |
| close s7 | tacticalV21 + T tweaks | 74.0 | 17.2 | 10.3 | 59.4 | 71.7 | 12.9 |
| hook s0 | reel socialV21 | 33.6 | 55.2 | 24.2 | 29.7 | 19.2 | 25.4 |
| hook s0 | F | 32.8 | 58.0 | 26.7 | 34.4 | 16.7 | 25.0 |
| hook s0 | tacticalV21 + T tweaks | 41.0 | 54.3 | 23.9 | 32.4 | 23.0 | 31.4 |

Why F loses on this reel: its filmic tone and warmer, dimmer fill take the white shirts from L* 77 to 66 in the wide views while the floor stays (ring L* 63 → 58), so white
on maple loses 3-5 dE (grey 16.7 → 12.6, shot 6: 14.9 → 5.5). F was chosen on the bench with a navy attack; with a white attack it is the wrong balance for wide views.

| id | what it tries to improve | parameters | compared against | result observed | cost | problems | decision | picture |
|---|---|---|---|---|---|---|---|---|
| L3-17 | should the V3 reel use F | style only swapped, reel overrides kept | reel styles, 3 reel frames | wide: white team worse (O dE 32.6→28.1, grey 16.7→12.6); close navy 11.8→14.0; hook ≈ | = | white kits grey in wide views | F NOT for the wide shots of this reel; hero shots: no gain worth a change | /tmp/gev3/light2/evidence/sheet_cmp3.jpg |
| L3-18 | F with more light on players | F + body 2.0, front 0.36 | F, wide s9 | O 28.1→29.0 | = | still under the reel style | discarded | /tmp/gev3/light2/st/wide_c1.jpg |
| L3-19 | F without the filmic shoulder | F grade, tone neutral | F, wide s9 | O 34.2, X 59.1 but grey O 14.2 (floor brighter too, floorL 54) | = | floor brighter | discarded | st/wide_c2.jpg |
| L3-20 | white attack on maple in wide views | tacticalV21 + light body 1.9, front 0.4, hemi 0.45, env k 0.75 (c5); + courtMaple (c7); + paint #285A88 (T2/T3) | reel tacticalV21, 3 wide frames | T3: phone min 24.8/21.7/23.6 → 28.1/24.2/27.9; grey O +6.6..+7.2; X worst +2.9/−1.0/+3.0 | = | ball dE −2.8..−4.9 (shot 3: 24.1, under our 25) | kept as opt-in style `tacticalV3` (byte-identical to the override test) | /tmp/gev3/light2/evidence/sheet_wide.jpg |
| L3-21 | navy kit on the dark hall in hero shots | socialV21 + body 2.25, front 0.34, hemi 0.34, env 0.54 | reel socialV21, close + hook | close X 11.8→11.8, hook O 33.6→34.0 | = | – | discarded | st/close_s1.jpg |
| L3-22 | same, by a brighter crowd behind | socialV21 light crowd 1.05, crowdRim 0.3 (± body 2.1) | reel socialV21 | close X 11.8→11.4/11.8 | = | what is behind #21 is the navy board, not the crowd | discarded | st/close_s2.jpg |
| L3-23 | ULTRA on a reel moment (lay-up, 0.62x speed) | reel edit, film frames 500-509, tier ULTRA | PRODUCTION, back to back | 4.26 → 7.68 s/frame (×1.8), load 6.0-12.2 | ×1.8 | blur hardly visible: the shot is slowed | – | /tmp/gev3/light2/evidence/ultra_crop_505.jpg |
| L3-24 | ULTRA on the fastest reel moment (hook dribble, real time) | film frames 40-49 | PRODUCTION, back to back | 3.04 → 7.80 s/frame (×2.6), load 7.6-9.6; clear streak on the moving leg and ball at full size, faint copies on the number; subtle at phone size | ×2.6 | 5 samples show copies on the shirt number | stays opt-in; see recommendation | /tmp/gev3/light2/evidence/ultra_hook_crop_45.jpg |
| L3-25 | E07 near crowd that reads as dolls | court-level camera beside the first rows (orbit target [-8.5, 8, 1.5], dist 5, yaw 270, pitch 95, fov 40): sharp (focus false, stands 0) / style default / `standsNear` 1 | each other | crowd Laplacian var 492 (dolls) / 22.2 / 14.0; at 3 m 4.6 → 3.4 (capped by maxR 0.011) | 0 | the style's stands blur already hides the dolls unless someone turns it off | kept as opt-in `standsNear` (default 0 = identical frames) | /tmp/gev3/light2/evidence/e07_fix.jpg, e07_abc.jpg |
| L3-26 | gev2-stills.mjs said it took the lock but did not | re-exec under tools/gev2/lock.sh when CHROMIUM_LAVAPIPE_THREADS (set only by lock.sh) is missing; GEV2_NOLOCK=1 to skip | callers that use lock.sh | direct call, call under lock.sh and call while the lock is held all finish (no nested wait) | 0 | marker variable is a heuristic (lock.sh is not a file of this line) | kept | – |

### ULTRA for the reel (recommendation for the 01:15 decision)
Whole reel in ULTRA = 1120 frames × 7.7-7.8 s ≈ 2.4 h of the render lock at the load measured tonight (PRODUCTION 3.0-4.3 s/frame ≈ 57-80 min). The gain is visible only
where something moves fast and large (hook dribble); in the wide tactical shots (≈ 17 s of the 37) and in the slowed replays it is not seen. Not "clearly better and
affordable" for the whole film: do not redraw the reel in ULTRA. If wanted, set `"tier": "ULTRA"` on shot 0 only (72 frames, ≈ +6 min).

### Recommendation for the V3 reel
Keep `socialV21` on the hero shots (F brings nothing measurable there). On the wide tactical shots 3, 5, 6, 8, 9 use `"style": "tacticalV3"` (opt-in, phone contrast of the
weaker team +2.5..+4.3 dE, white shirts stand off the boards); watch the ball on shot 3 (ball dE 29.0 → 24.1).

## Round 3 (reel `edit_v001_final.json` updated cameras; V3 round-2 bodies `/tmp/gev3/int2`; pictures in `/tmp/gev3/light3`)
Timings: same session, 4 cores shared, PRODUCTION / ULTRA / ULTRA_ADAPT rendered back to back (s/frame without the first frame of each range).

| id | what it tries to improve | parameters | compared against | result observed | cost | problems | decision | picture |
|---|---|---|---|---|---|---|---|---|
| L3-27 | ULTRA shows separate copies on a fast camera turn (reel f40-45, headband / white shirt edges) | `--tier ULTRA_ADAPT`: before each frame the scene is posed at both ends of the shutter; heads/hands/feet bones of all players + ball + 5x9 court grid projected; max motion D (px of a 1080 wide frame); sub-frames n = clamp(ceil(D/6), 4, 10) | ULTRA (5 sub, 0.35) | D measured 12-16 px at f40-45 -> 4 sub-frames: copies still visible at 1080 (spacing 4 px) | as ULTRA | 6 px between sub-frames is too much for a high-contrast edge | replaced by L3-28 | crop40.jpg |
| L3-28 | same | px 2, min 4, max 8; past 8 the shutter shortens (k = 2*8/D) | ULTRA, PRODUCTION | f40: 8 sub-frames, stepped contours of ULTRA on the shirt/shoulder become a smooth smear (zoom 3x); faint lines left only at 3x zoom. Sub-frames chosen on the tested frames: f40-45 8; f128 5 (=ULTRA, bit-identical picture); finishes f505-508 4-5, f710-713 6-8 (f70 local: shutter x0.89), f863-866 4-6, f649-651 4 | ULTRA | s/frame P / ULTRA / ADAPT: f40-45 2.14 / 3.70 / 5.17; f127-129 2.08 / 3.84 / 4.19; f504-508 1.72 / 3.16 / 2.75; f649-651 1.96 / 3.12 / 2.64; f710-713 1.83 / - / 4.17; f863-866 1.65 / - / 2.61 | +40 % over ULTRA on fast frames | KEPT as opt-in tier (no default changed) | zoom40.jpg, crop40b.jpg |
| L3-29 | owner test: a stranger points to the better picture at 360 px (f128, 505, 650) | PRODUCTION vs ULTRA_ADAPT, Lanczos to 360 | PRODUCTION | not noticeable: mean abs diff 0.62-0.84 grey levels, gradient energy at 360 px -1 to -3 %; f42 (fast turn) -5 % and reads softer, not better. At 1080 the finish ball loses some seam crispness; ball, fingers, feet stay readable | - | motion blur at phone size is below what the eye sees in the finishes (they are slow motion: 7-11 px over the shutter at 1080 = 2-4 px at 360) | DISCARDED as "difference the owner notices"; tier kept for no-copies + cheaper slow shots | pairs_360.jpg, pairs_360_fast_finish.jpg, crop505.jpg |

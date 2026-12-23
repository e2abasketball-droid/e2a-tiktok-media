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

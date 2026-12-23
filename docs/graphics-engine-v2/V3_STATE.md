# Graphics Engine V3.0 — state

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

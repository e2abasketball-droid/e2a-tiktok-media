# Animation priorities from data (Innovation Lab QC V2, 2026-12-20)

Question: of the movement transitions the owner keeps flagging, which ones do we fix first? Answer from measurements on
the engine's own motion, not from taste.

## How it was measured
- `python3 -I tools/lab/qc/inspector.py --catalog --sample 20 --skeleton --out /tmp/lab/qc/inspect`
- 43 plays: the 23 catalogue plays (`tools/lab/play_catalog.py`, V3.3 bodies solved for all of them) + a deterministic
  sample of 20 other plays from `template/tactical/plays/` (root motion only). 0 plays failed to sample.
- Per player, 15 transition types are detected automatically from the engine dump and the play's ball events (definitions
  in `inspector.py` `TRANSITIONS`/`windows()`); a window of 0.7–1.0 s around each is measured: peak horizontal
  acceleration of the body centre (0.1 s window), jerk, body yaw rate, and on solved bodies the pelvis acceleration and
  drawn-foot slides (toe + ankle on the floor moving > 1.2 m/s, leg_audit33 SLIDE).
- Limits (sources in `tools/lab/qc/limits.py`): 14 m/s² = ERROR (above the floor-friction bound μg with μ ≤ 1.3 plus
  margin; team-sport peak decelerations reported around 8–10 m/s², Harper et al. 2019, not live-verified); 8 m/s² = alert.
- **The owner's own list of 15 transitions was not found in the repo or project memory**; the 15 below are reconstructed
  from the brief's examples (run→stop, run→catch, catch→shot, closeout, slide→sprint, screen→roll/pop) plus the other
  transitions the engine produces. Rename/merge freely; the inspector keys are one dict.
- Windows of different types can overlap (a start out of a screen is also "screen→roll/pop"), so counts are not additive.

## Ranking (sorted by number of windows above the 14 m/s² ERROR bound)
| rank | transition | windows (plays) | ERROR windows (acc > 14) | acc median / p90 / max (m/s²) | share > 8 | jerk p90 (m/s³) | yaw p90 (deg/s) | solved pelvis acc p90 | foot slide share / p90 (m/s) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | stand → run | 201 (39) | 32 (16 %) | 10.0 / 15.6 / 19.2 | 80 % | 145 | 874 | 16.9 | 55 % / 3.63 |
| 2 | run → stop | 226 (40) | 29 (13 %) | 10.4 / 14.6 / 19.2 | 80 % | 136 | 724 | 15.8 | 65 % / 3.76 |
| 3 | cut / change of direction | 27 (18) | 15 (56 %) | 14.1 / 17.7 / 22.5 | 100 % | 145 | 720 | 19.9 | 60 % / 3.01 |
| 4 | screen → roll / pop | 26 (16) | 9 (35 %) | 12.3 / 16.3 / 19.0 | 96 % | 150 | 1586 | 17.1 | 53 % / 4.02 |
| 5 | run → catch | 18 (17) | 7 (39 %) | 13.3 / 17.3 / 18.3 | 89 % | 148 | 1264 | 15.9 | 90 % / 3.50 |
| 6 | run → set screen | 30 (19) | 6 (20 %) | 11.9 / 17.0 / 18.7 | 93 % | 151 | 986 | 17.5 | 94 % / 4.85 |
| 7 | closeout | 47 (26) | 6 (13 %) | 11.7 / 15.3 / 19.2 | 98 % | 124 | 714 | 18.3 | 70 % / 3.28 |
| 8 | catch → shot | 18 (18) | 5 (28 %) | 11.2 / 15.2 / 16.6 | 67 % | 141 | 1020 | 15.5 | 67 % / 3.44 |
| 9 | help → recover | 2 (2) | 2 (100 %) | 16.9 / 17.3 / 17.4 | 100 % | 143 | 618 | 17.6 | 100 % / 3.97 |
| 10 | dribble → shot | 5 (5) | 1 (20 %) | 11.9 / 16.0 / 18.5 | 60 % | 150 | 308 | 16.0 | 100 % / 1.64 |
| 11 | dribble → pass | 7 (7) | 1 (14 %) | 9.0 / 14.7 / 16.0 | 71 % | 137 | 827 | 14.9 | 80 % / 3.54 |
| 12 | pass → move | 9 (8) | 0 | 10.0 / 13.5 / 13.9 | 67 % | 107 | 1681 | 12.9 | 33 % / 2.33 |
| 13 | slide → sprint | 4 (4) | 0 | 8.6 / 9.8 / 10.4 | 75 % | 45 | 915 | 8.0 | 100 % / 2.62 |
| 14 | catch → pass | 14 (10) | 0 | 0.0 / 8.4 / 11.7 | 14 % | 36 | 688 | 10.3 | 75 % / 2.29 |
| 15 | stance → slide | 34 (24) | 0 | 6.8 / 7.9 / 12.8 | 9 % | 88 | 373 | 8.7 | 40 % / 2.62 |

Worst single windows: `realism-v3-2-abc` O1 cut 22.5 m/s²; `zone23-a-nail` X5 start/closeout 19.2; `hammer-a-skip` O1
start 19.1; `spain-a-roll` O5 screen→roll 19.0; `horns-rp-a-help` X4 start 18.3 (the solved pelvis reaches 21.4 m/s²: the
body does not hide it). Across all 43 plays the ACCEL ERROR spans split **18 speed-up, 12 brake, 15 turn**; there are also
**22 BODY_YAW_RATE ERRORs** (> 1080 deg/s for ≥ 0.067 s) and 136 yaw alerts (> 600 deg/s; many sit exactly at 687 deg/s =
12 rad/s, which looks like the rig's own turn-rate cap).

## What to fix first (priority list)
1. **Stand → run and run → stop (ranks 1–2): the volume problem.** 427 windows in 40 of 43 plays, 61 above the friction
   bound, 80 % above 8 m/s². Every reel has dozens of them. Fixing the run profile once (generator / sampler) improves
   every play.
2. **Cut / change of direction (rank 3): the severity problem.** Smallest count but 56 % of cuts exceed 14 m/s² and the
   median (14.1) is already over the bound: players turn at speed on a radius a human cannot hold. Cause is geometric
   (tight curve at full speed), not the easing: needs a minimum turn radius r ≥ v²/9 in the play generators.
3. **Screen → roll/pop and run → set screen (ranks 4 and 6):** high acceleration *and* the highest yaw p90 (1586 deg/s)
   and the highest drawn-foot slide rate (94 % of run→screen windows, p90 4.85 m/s): the screener turns on the spot while
   accelerating. This is the "body overlap / skating at screens" family the owner already rejected.
4. **Run → catch (rank 5):** 39 % ERROR, yaw p90 1264 deg/s, foot slides in 90 % of windows: the receiver brakes and
   turns to the ball in one frame range.
5. Closeout (rank 7) is frequent (47) and almost always above 8 m/s² (98 %) but only 13 % above 14: it improves with
   item 1. Catch→shot, help→recover, dribble transitions follow.
6. Low priority by data: slide→sprint, catch→pass, stance→slide (no ERROR windows).

## Opt-in prototype for rank 1–2: `tools/lab/qc/accel_retime.py` (no engine change, new play ids only)
Idea: keep every run's path, start time, end time and stop spots; change only *when* the player is where along the path,
from the generators' minimum-jerk-like ease (peak 5.77·D/T²) toward a smoothed bang-bang profile (theoretical floor
4·D/T²). Each candidate is evaluated on a Python port of the sampler's clamped spline and accepted only if the drawn peak
drops ≥ 10 %, peak speed rises ≤ 10 % (and ≤ 8 m/s), and no player moves more than 0.25 m at any ball event or mark inside
the run. Battery: `python3 -I tools/lab/qc/fix_battery.py --out /tmp/lab/qc/fix/all` (23 catalogue plays, measured with
`compare_fix.py` = the same qc2 checks + ball validators before and after).

| metric (23 catalogue plays) | before | after |
|---|---|---|
| runs retimed | – | 71 |
| ACCEL ERROR spans (> 14 m/s², ≥ 0.1 s) | 34 | 30 (−12 %) |
| ACCEL HEURISTIC spans (> 8 m/s²) | 453 | 389 (−14 %) |
| other ERRORs (ball validators, facing, overlap...) | 20 | 20 (no new error) |
| player displacement at ball events / marks | – | median of per-play max 0.078 m, worst 0.351 m |

`horns-rp-a-help` in detail (with V3.3 bodies): root peak acc O5 15.9→11.1, O1 11.0→9.3, O4 10.9→9.3, X5 12.4→10.7,
X4 18.3→15.5 m/s²; drawn-foot slide alerts 5→3; X1 (curved run) is left untouched because no candidate improved it.

**Verdict:** a real but modest win (−12 to −14 %), safe (no new errors, small sync shifts), worth adopting as an opt-in
generator post-pass. It does **not** remove most ERRORs: a run-length check shows the 60 runs above 14 m/s² have a median
length of 4.1 m in 1.55 s, i.e. their duration is already enough for ~9 m/s² with a clean minimum-jerk profile; the excess
comes from the keyed profile shape and from curvature at speed (15 of 45 ERROR spans are turns). The bigger fix is
upstream in the play generators: (a) emit runs as true minimum-jerk / bang-bang along arc length with a minimum duration
T ≥ sqrt(5.77·D / 9 m/s²), (b) cap turning so v²/r ≤ 9 m/s², (c) cap body yaw at ~600 deg/s outside explicit pivots.
Those are generator changes for the owner to approve; nothing here changes an engine default or an approved play.

## Limits of this analysis
- Root (body-centre) metrics are exact for what the sampler outputs; the solved pelvis confirms them (p90 15.5–19.9 m/s² in
  the top transitions) but legs are not judged here.
- FOOT_SLIDE_GEOM uses leg_audit33's 1.2 m/s with a 6 cm toe-height test; touchdown frames may be included, so read the
  share as relative, not absolute. Planted-anchor SKATE (ball_state_audit33 port) measured 0 on every catalogue play with
  this branch's engine (anchors do not move); the Last Man V002 report's 8 micro-slides were measured on branch b40wnr's
  engine, which differs in `realism-v3-3/library33.ts` and `motion33.ts`.
- Thresholds are cited but were not live-verified from this container.

# B. Motion matching on the E2A mocap library (feasibility)

Status: **EXPERIMENT RUN (2026-12-20)**. Verdict: **STOP for now** (database far too small, raw mocap contacts unclean).
Current V3.3 procedural locomotion is 10-30x better on foot skating. Revisit only after >= 10 minutes of E2A-owned
locomotion mocap exist.

## Problem
Would a motion-matching locomotion layer (nearest-neighbour search in a pose-feature database, Clavet 2016 style) give more
natural run -> stop -> cut motion than the procedural gait of Realism V3.3?

## What the library actually contains (verified in source)
- The player GLBs (`template/public/players3d/*.glb`) carry only an `E2A_rest` animation: no clip library.
- Locomotion is **procedural** (`template/src/t3d/realism-v3-3/library33.ts` / `motion33.ts`: footsteps from the track
  speed, cadence 2.0-4.4 steps/s, duty factor, plants, pivots).
- The only real mocap = `template/src/t3d/clips/screen-roll-5452.json` + mirror `5452m` (E2A own take
  E2A_26_BLOQUEO_GIRO_Y_ROLL..., 92 frames each at 29.97 fps, 23 joints): approach -> brake -> plant -> set -> pivot -> roll.
  That is exactly a run -> stop, so it is a fair (if tiny) database: **184 frames, 6.1 s**.

## Experiment (`tools/lab/research/motion_match.py`)
- Features per frame, local body frame (forward from the hips line): future root offsets +10/+20/+30 f, future facing,
  foot positions, foot velocities, root velocity (22 dims, group-normalised weights). Mocap scaled to each player's pelvis
  height; floor = 10th percentile of the lowest foot point.
- Query = each player's TACTICAL root track from the engine dump of `horns-rp-a-help` (`scripts/lab-qc-motion-dump.mts`,
  30 Hz). Search every 5 frames or at clip end, bias for continuing. No root-motion warping (honest baseline).
- Same metrics for MM and for the CURRENT engine output (V3.3 solved skeleton from the same dump):
  skate = horizontal speed of the lowest foot point (heel or toe) while below 3 cm, on moving frames.
- Self-test (query = the mocap's own root track): traj error 0.088 m, 3 jumps, 96.7 % contiguous playback, facing agrees
  with the running direction 100 % -> the matcher is correct.

## Results (horns-rp-a-help, 313 frames per player)
| player | engine skate m/s (mean / p90) | MM skate m/s | engine foot-lock stretch p90 m | MM stretch p90 m | MM traj err m | MM jumps | pop m |
|---|---|---|---|---|---|---|---|
| O5 (screener, run -> stop -> roll) | 0.08 / 0.30 | 2.53 / 5.28 | 0.23 | 1.55 | 0.54 | 55 | 0.097 |
| X5 | 0.11 / 0.44 | 2.23 / 5.06 | 0.23 | 1.07 | 0.43 | 51 | 0.075 |
| X4 (5.9 m/s sprint) | 0.10 / 0.22 | 2.58 / 5.92 | 0.24 | 1.06 | 0.49 | 57 | 0.069 |
| O1 | 0.07 / 0.20 | 1.85 / 4.47 | 0.21 | 0.92 | 0.37 | 53 | 0.071 |
| O4 | 0.10 / 0.37 | 2.51 / 4.88 | 0.23 | 1.25 | 0.36 | 58 | 0.067 |
Bias sweep (continue-bias 0.15 / 1 / 5): jumps 55 -> 48 -> 20 for O5, but trajectory error rises 0.54 -> 0.65 m and the pop
at each jump grows 0.10 -> 0.16 m; skate stays ~2.4 m/s. Speed coverage: 79-100 % of moving frames inside the database
speed range, but **0 % of standing frames** (no idle in the database).

Caveat measured by the self-test: the raw mocap itself skates 1.13 m/s by this metric (its contacts are only clean after
`skelclip.ts` pins them with anchors at render time), so ~1.1 m/s of the MM number is source noise; the remaining ~1 m/s is
the database mismatch (one action, no idle, no root-motion warping).

## Verdict and next steps
- **STOP**: with 6 s of one action the matcher jumps every ~6 frames; it cannot beat a procedural gait that is built to have
  pinned feet.
- What would make it viable: >= 10 min of E2A-owned takes (idle, walk, jog, sprint, stops both feet, 45/90 deg cuts, shuffle,
  backpedal, closeout), cleaned contacts (the existing `skelclip` anchor solver), root-motion warping + foot-lock IK. That is a
  capture project (see A: markerless capture needs a fixed camera; or the owner's mocap pipeline on the Windows PC).
- Cheap win that IS supported by the data: use motion matching only as an OFFLINE QC/reference: compare a procedural stop
  with the nearest real stop in the database (timing of brake -> plant), not as the runtime animator.

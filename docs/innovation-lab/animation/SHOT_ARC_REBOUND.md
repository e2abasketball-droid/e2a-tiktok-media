# Shot arc (gravity-true) + offline rebound bake — Lab shotarc (S2 wave 3, 2026-12-21)

Follows S2_TECH_RADAR.md #9 (ADOPT gravity-true shot arc, opt-in) and #10 (TRIAL Rapier as an OFFLINE rebound bake).

## 1. `play.shotArc = 'gravity'` (engine edit, OPT-IN) — `template/src/tactical/play.ts`

- Jump shots (`type: 'shot'`) fly `z = lerp(r0z, aimz, u) + ½·g·τ·(T−τ)` (g = 9.81) between the SAME release point/time
  and the SAME rim aim/time as today. Horizontal path unchanged; no retiming. Apex = what gravity gives for T
  (spain-b-pop: 4.34 m instead of the fixed 4.75 m; entry 37–38° instead of 45°; a_z −9.81 instead of −12.7).
- Made shot: the net drop starts with the gravity arc's own arrival speed (same `0.35·vArc` braking).
- Missed shot: unchanged `missPos` (or the bake, §2). **Layups and dunks unchanged** (radar: a gravity layup with the
  same T would be too flat, 16° entry → would need retiming = new play ids).
- Also new, opt-in: shot event field `missPath: [[dt, x, y, z], …]` (dt after t1), sampled linearly by `bakedAt`
  instead of `missPos`; after the last key the ball rests on it.
- Without the flag / field the engine is byte-identical: `tools/lab/shotarc/parity_hash.mts` (sha256 of ball +
  players sample at 30 Hz) gives **649/649 plays identical** before (git stash) vs after; 10 plays dumped with
  `scripts/dump-play-frames.mts` at 120 Hz are byte-identical (cmp), incl. misses, reb, dunk (bhbs), layup, V3.3 5v5.
- **Scope note:** the V3.3 athletes (`athleteRenderer: 'v33'`, motion33 `flightOf`) ALREADY fly shots on a gravity arc
  from the body-derived release point; the flag fixes the play.ts sampler = legacy renderer, 2D, dumps/validators,
  overlays that sample the ball, and the post-basket drop. The V3.3 miss path still uses `sample()` → a `missPath`
  bake is also what V3.3 shows after a miss.

Unit test: `cd template && node --experimental-strip-types ../tools/lab/shotarc/test_shot_arc.mts` → 47/47 PASS
(4 shot plays: same release/arrival, a_z = −9.81 at every 240 Hz sample, apex and entry angle = analytic formula of
research9/shot_arc.py within 2 mm / 0.3°, entry 30–55°, made drop continuous, players and pre-shot ball unchanged;
layup + dunk plays identical with the flag; `bakedAt` lookup).

New play: `template/tactical/plays/spain-b-pop-garc.json` = spain-b-pop + `shotArc: 'gravity'`.
Gates: `test-play.mts` 22/22 PASS; ball suite 13/15 = identical to spain-b-pop (PASS_LOWER_BODY, PASS_ORIENTATION are
pre-existing heuristics of the base play); qc2 ERROR 5 / HEURISTIC 167 / HUMAN 2 = identical to spain-b-pop (player
ACCEL + one trunk interpenetration, pre-existing, not ball).

## 2. Offline rebound bake — `tools/lab/shotarc/rebound_bake.py`

    python3 -I tools/lab/shotarc/rebound_bake.py --play <miss play> --new-id <new id> [--gravity] \
        [--model analytic|rapier] [--compare --rapier-modules <tmp>/node_modules] [--report r.json]

- Takes the play's ring contact (`missHitOf`) and the flight's arrival velocity (`bake_state.mts`, legacy or gravity
  arc), simulates the free ball until the next ball event / play end, writes 120 Hz keys into the shot's `missPath`
  of a NEW play id (refuses existing ids; exit 2 if the ball would go in).
- `analytic` model (default, no dependency): FIBA torus ring, board box, floor; impulse contacts e = 0.82 floor /
  0.60 rim / 0.65 board, Coulomb friction capped at the sphere rolling limit (spin not tracked), drag Cd 0.47, rolling
  resistance 0.15 m/s². Same geometry/coefficients as research9's bench. `rapier` model: `rapier_sim.mjs`, same scene in
  `@dimforge/rapier3d-compat` 0.21.0 (Apache-2.0, checked on npm), installed only in a throwaway /tmp dir, never in package.json.
- Canonical cases analytic vs Rapier: floor drop 1.8 m bounce 1.186 vs 1.181 m; board normal hit and ring-top drop
  ≤ 5 mm apart; floor skid at 4 m/s: analytic loses more horizontal speed (0.57 m apart after 1 s; Rapier's solver
  does not reach the rolling limit). Real shot (zone32d miss, ring → board → up): RMS 0.37 m over 0.8 s, max 0.65 m;
  rebound apex 3.88 (analytic) vs 4.17 m (Rapier). The two models agree on contacts and direction, not to the cm.
- Unit tests: `python3 -I tools/lab/shotarc/test_rebound_bake.py` → ALL PASS (drop height with drag, board e, make
  detection, rim contact, never under the floor, deterministic, committed bake play keys/speed/end).
- New play: `template/tactical/plays/zone32d-c-shot-boxout-rbake.json` = zone32d-c-shot-boxout + `shotArc: 'gravity'`
  + Rapier `missPath` (151 keys, 1.25 s: ring 0.4 ms, board 60 ms, up to 4.17 m, ball at 1.07 m at the play end).
  Re-running the bake gives a byte-identical file (deterministic). Gates: test-play 25/25 PASS; ball suite 13/15 =
  identical to the base (BALL_SINGLE_STATE, PASS_LOWER_BODY pre-existing); qc2 ERROR 7 / HEURISTIC 43 = identical to
  the base; max ball speed after the miss 7.7 m/s; closest ball-player while the ball is below 2.1 m: 1.41 m.

## 3. Preview tool

`template/src/lab/shotarc/{ShotArcStill.tsx,entry.tsx}` (own entry, Root.tsx untouched) + `tools/lab/shotarc/still_props.py`
(side camera perpendicular to the shot, measured apex/entry/a_z in the caption, dashed comparison path):

    python3 -I tools/lab/shotarc/still_props.py --play spain-b-pop-garc --ghost spain-b-pop --out /tmp/p.json --title "..."
    cd template && flock /tmp/lab/render.lock npx remotion still src/lab/shotarc/entry.tsx ShotArcStill out.jpg --props=/tmp/p.json --gl=swangle ...

Showroom `SHOWROOM/S2/C_shotarc/`: `shotarc_before_engine_arc.jpg`, `shotarc_after_gravity_arc.jpg`,
`shotarc_pair_before_after.jpg`, `shotarc_rebound_bake_rapier.jpg` (legacy athletes, so the ball drawn IS `sample()`).

## 4. Limits / next
- Bake: no players (a rebounder's hands are not colliders), no net, no spin/backspin, no stanchion; it covers the free
  ball only until the next event (a `reb` event still uses its own gravity flight from the ring contact).
- `missPath` keys are linear at 120 Hz (velocity is piecewise constant; fine for 30 fps renders).
- Owner decision needed before any production play uses `shotArc` (it changes how high every shot looks: −0.4 m apex).
- Next: bake + `reb` event chaining (simulate until the ball reaches the rebounder's catch window, then hand over).

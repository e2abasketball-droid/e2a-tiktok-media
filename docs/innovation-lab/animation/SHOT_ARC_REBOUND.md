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
- ~~Next: bake + `reb` event chaining~~ → done in §5 (Lab rebchain, wave 6).

## 5. Chained rebound: bake → catch window → rebounder → possession (Lab rebchain, S2 wave 6)

    python3 -I tools/lab/shotarc/rebound_chain.py --play <miss play> --new-id <id> [--hit H --hit-lat L] [--extend S] [--report r.json]
    python3 -I tools/lab/shotarc/gen_rebchain_plays.py            # the two committed plays (deterministic, refuses existing ids)

1. Simulates the miss (analytic model of §2, no dependency; Rapier not needed/installed).
2. **Catch window**: ball 2.0–3.4 m, apex or descending (vz ≤ +0.25 m/s), ≥ 0.25 s after the ring, ≥ 0.75 m from the
   ring axis (no basket interference), and **before the first floor contact** (after it = loose ball, not a rebound).
3. **Rebounder = first to reach it**: each candidate starts from his first rest after the shot (boxing out / boxed out);
   the move to the catch spot must be feasible with `tools/lab/motion/feasible.py` (human limits; QC_SAFE profile only as
   a reported fallback) and end 0.30 s before the catch (two-foot jump, apex = catch); jump H = (z − 2.12)/1.10 ≤ 0.75 m
   (V3.3 overhead catch point measured: H 0 → 2.12 m, H 0.5 → 2.67 m). Pass 2 measures every plausible candidate's REAL
   body catch-point offset (`chain_state.mts` = engine `rebBallP(body(t1))` through the exported `flightAt33`) and re-picks.
   Every candidate's verdict (catch time or the feasible.py reason) is in the report.
4. Writes the winner's move + standstill, a `reb` event `{t0 = ring contact, t1 = catch, H, to, path}` and the hold.
5. **Exact hands**: retimes t1 (same window, the player waits) to the key passing closest to his hands, solves H for the
   height, refuses above 12 cm, blends the last residual (here 2.7 / 1.2 cm) into the path's last 0.2 s → last key ==
   V3.3 catch point == `to`. `finalize()` re-checks after the generator adds the kick-out pass / face actions.

**Engine (OPT-IN, only when a `reb` event has `path`)**: `play.ts` reb flight follows `path` (`bakedAt`); the hold after a
pathed reb lowers the ball from the catch point to the hand spot over `REB_SECURE` = 0.4 s. `motion33.ts` flightOf/flightAt:
keyed path + residual blend to the body catch point over the last 0.25 s, velocity by 1 ms difference (the V3.3 catch
"give" uses it). Parity: `parity_hash.mts` 672/672 existing plays identical before (git stash) / after.

**Plays** (same missed three, hit 0.10 / hitLat 0.125, gravity arc; carom long to the weak-side block):
| play | scene | chain result | test-play | ball suite | qc2 ERROR (base 7) |
|---|---|---|---|---|---|
| `zone32d-c-rebchain-def` | base 2-3 zone, X5 boxes out O4 | **X5 defensive rebound** 3.967 s, z 2.91 m, H 0.67, possession O → X | 25/25 | 14/15 (PASS_LOWER_BODY pre-existing; base 13/15) | 6 (all base ACCEL X3/X5; BALL_SINGLE_STATE gone) |
| `zone32d-c-rebchain-off` | X5 ball-watches into the lane, O4 crashes unboxed | **O4 offensive rebound** 4.058 s, z 2.44 m, H 0.23, kick-out to O1 (possession stays O) | 28/28 | 14/15 (same) | 4 (base ACCEL X3) |
ball_state V2 / ownership_suite.run on both: no FAIL; REBOUND frames present; owner sequence O1 → O3 → X5 / O1 → O3 → O4 → O1.
`ownership_suite.py` matrix unchanged 18/18. V3.3 at the catch: palms 0.133 m from the ball centre (= Rebound IQ reb2-open),
ball speed through the catch 5.7 / 6.5 m/s (no jump); legacy sampler ≤ 8.8 m/s through catch + secure.

Tests: `python3 -I tools/lab/shotarc/test_rebound_chain.py` (catch window ×7, rebounder choice ×5, per play: event shape,
window, hands = V3.3 catch point, palms, V3.3 continuity, ownership/ball_state clean, REBOUND state, possession change,
legacy continuity; determinism = re-generation byte-identical). Stills: `tools/lab/shotarc/still_props_v33.py` (Tactical3D,
v33, cinema) → `SHOWROOM/S2/C_rebchain/` (def X5 catch, off O4 catch front + side, sheet).

Limits: same physics limits as §2 (no player colliders: a body in the flight path below 1.95 m is REFUSED, not deflected;
no tip-outs, no spin); the catch is always a two-hand overhead V3.3 catch with a standing two-foot jump (no running
rebound, no one-hand tap); scene design (who boxes out) and the miss parameters were chosen by a scan, the chain only
decides who reaches the ball. `rebArc` overlay/title did not show in the stills (not investigated). Not for production
without owner review (needs `shotArc` approval too).

## 6. Rebound clips + frame-by-frame motion check (Lab rebclip, S2 wave 7)

    python3 -I tools/lab/shotarc/clip_props_v33.py --play <reb play> --out p.json      # release -> catch -> landing -> first action, <= 4.5 s
    cd template && npx tsx scripts/lab-qc-motion-dump.mts tactical/plays/<play>.json md.json 120
    python3 -I tools/lab/shotarc/rebclip_motion.py --play <play> --mdump md.json --opp <box-out opponent>
    python3 -I tools/lab/shotarc/gen_rebclip_plays.py        # zone32d-c-rebchain-def-lj (new id)
    python3 -I tools/lab/shotarc/test_rebclip.py [--fast]    # 41/41 PASS (29 with --fast)

- **Invisible ring / rebArc / title in the wave-6 stills (fixed, props only)**: every Tactical3D overlay is age-faded
  (fade-in 0.25 s, ring grow 0.3 s) and the stills were rendered at `--frame=0` with overlays starting at 0 -> alpha 0.
  `still_props_v33.py` now starts them at shot-local -0.5 s. No engine change.
- `rebclip_motion.py`: palms vs ball (PALM_GAP > 0.19 m from the centre while owner), joint/ball teleport per 120 Hz frame,
  jump take-off / apex / landing from the ankles vs the ballistic air time, landing owner, capsule body gap rebounder vs
  opponents (INTERPENETRATION < 0). Exit 1 on errors.
- Defects found in `zone32d-c-rebchain-def` (wave 6): (1) X5 pelvis drops to 0.15 m (sits on the floor) at 2.80-2.95 s,
  caused only by the `reb` event (compile33 merges the box-out move with the chain's 0.27 m approach drift and cuts it at the
  jump stop); base play has pelvis >= 0.94 m; (2) jump too high (ankles +0.79 m, pelvis 1.82 m); (3) right elbow swivel
  snap 30 m/s. `zone32d-c-rebchain-def-lj` = same chain with `h_max 0.55` (catch z 2.71, H 0.464) + existing opt-in
  `v33still` X5 [3.15, 3.75] + `finalize(tol 0.10)` (hands re-solved, 8.5 cm re-blended): pelvis >= 0.70 m, ankles +0.57 m,
  air time ratio 0.99, palms 0.134 m, elbow max 15 m/s. qc2 X5 MV_* 9 -> 4 (PELVIS_LOW, FOOT_SLIDE, 2 PELVIS_POP gone);
  ERROR ACCEL 6 = base tracks; ball suite 14/15 (= wave 6). test-play 24/25: Realism-V2 hook ball (legacy, not the V3.3
  render) steps 0.14 m one frame 0.28 s after the catch (16.2 m/s; wave-6 def has the same step at 14.6 m/s).
- Clips (V3.3, cinema, 1080x1920, 79-85 s render each at concurrency 3) + frame strips -> `SHOWROOM/S2/C_rebclip/`.
  qc2 --visual-qa --kind silent_3d_prototype: floor flicker 0 bad / 0 blinks; LOCAL_BLINK/DROPOUT heuristics = camera dolly
  (checked on crops). Remaining: O4 elbow swivel 20 m/s for 1-2 frames (engine arm IK, untouched); box-out has no body
  contact (min gap 0.49 m).

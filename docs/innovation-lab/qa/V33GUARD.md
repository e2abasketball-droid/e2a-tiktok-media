# v33guard — V3.3 hand-off crash guard, Lab assets race swap, qc2 skeleton scan of the S2 plays (Lab S2 wave 4, 2026-12-21)

Base f44ffc75, branch `lab/v33guard`. Tests: `cd template && npx tsx src/lab/v33guard/v33guard.test.mts` (5 tests).

## 1. motion33 hand-off crash (engine edit, CRASH-ONLY)
Cause: `presentSpot` / `takeSpot` in `template/src/t3d/realism-v3-3/motion33.ts` used `bodyOf(...)!`. `bodyOf` is null when the
player has no V3.3 clip (play not `v33: 'compile'`, or player not in the compiled set = `legacy-fallback`). Any hand-off then
threw `Cannot read properties of null (reading 'pelvis')` inside `ballV33` (every frame under `athleteRenderer: 'v33'`), and in
qc2 / qc-realism-v33 / motion-dump-v4 (skeleton solve failed).
Fix: the missing body is replaced by the player's track position at pelvis height (`trackPelvis`, the same fallback the receiver
side already had). When both bodies exist the arithmetic is the same expressions on the same values.

Scan (all 654 files in `tactical/plays`; the guarded functions are only reachable from hand-off branches, so every hand-off play
— 21 — is solved over each hand-off window at 120 Hz + the whole play at 30 Hz): **15 crashed before, 0 after.**
Unblocked (all non-compiled, every player legacy-fallback): chicago-a-take, chicago-v2-a-trail, chicago-v2-b-under,
chicago-v3-trail-drive(-ss), chicago-v3-under-three(-ss), lab-s2-zoom-tb, pfh-give, pistol-a-under(-ss), pistol-b-over(-ss),
spanoulis-a-trail, spanoulis-b-under. (`lab-s2-zoom` is not an installed play: situations.json `installed: false`.)

Parity (`scripts/lab-v33guard-dump.mts`: sha256 of every float of ballV33 + motionV33 at 30 Hz and 120 Hz in hand-off windows +
athleteV33 bones/hips/scale/cloth at 10 Hz, ORIGINAL vs guarded motion33.ts): **33/33 plays that already solved are
byte-identical** (6 compiled hand-off plays bhbs, bsts, bsts-v2, bsts-v3, e2al41-dho, realism-v3-3-5v5 + 27 others, compiled and
not). 3 plays first showed a different hash in the multi-play run only because they ran right after a play that crashed in the
"before" run; run alone (fresh process) before = after (pre-existing cross-play cache effect, see §4).

Still: `SHOWROOM/S2/C_v33guard/lab-s2-zoom-tb_handoff_v33_guarded.jpg` (t = 6.06 s, VIS3Lab, v33) and a side-by-side with the
compiled copy `-v33c`.

## 2. Assets readiness race: Lab comps swapped
`EXP11.tsx`, `exp11/chrono33.tsx`, `real3d/Real3D.tsx` (2 comps), `shotarc/ShotArcStill.tsx` now import
`lab/stable/useAssetsCommitted` (`as useAssets`). Only `lab/vis3/raceProbe.tsx` still imports `Probe.useAssets` (it is the probe).
Tactical3D's own `useLogo` is NOT changed: analysis + measured evidence + patch in `qa/USELOGO_RACE_PROPOSAL.md`
(probe `UseLogoRace`: current 8/12 and 6/12 frames ready-while-empty, proposed 0/12 and 0/12).

## 3. qc2 skeleton/realism checks on the session-2 plays
None of the 14 `lab-s2-*` plays is V3.3-compiled, so under v33 every player is the legacy rig (legacy-fallback). The qc2 ERRORs
are the legacy hold pose (ball 12–19 cm off the palm for 1–2 frames) and one trunk contact. Cheap fix under NEW ids: the same
play with `v33: 'compile'` (tracks / ball unchanged) = `tactical/plays/lab-s2-*-v33c.json` → **0 ERROR on all 14**,
heuristics 87–214 → 9–34. (`lab-s2-zoom-tb` crashed qc2's skeleton solve before the guard.)

| play | qc2 (original, not compiled = all legacy-fallback) | ERROR detail | qc2 `-v33c` (v33=compile) |
|---|---|---|---|
| lab-s2-backdoor-text | REVIEW E0 H87 | - | REVIEW E0 H9 |
| lab-s2-flare | FAIL E1 H128 | BALL_PALM_GAP O2 6.367s 0.14>0.1 | REVIEW E0 H22 |
| lab-s2-nail-help | FAIL E1 H97 | BALL_PALM_GAP O2 3.533s 0.17>0.1 | REVIEW E0 H14 |
| lab-s2-pnr-blitz | FAIL E1 H168 | BALL_PALM_GAP O3 7.7s 0.122>0.1 | REVIEW E0 H34 |
| lab-s2-pnr-drop | FAIL E2 H133 | BALL_PALM_GAP O1 5.9s 0.185>0.1; BALL_PALM_GAP O1 6.467s 0.118>0.1 | REVIEW E0 H30 |
| lab-s2-pnr-hedge | REVIEW E0 H139 | - | REVIEW E0 H30 |
| lab-s2-pnr-ice | FAIL E2 H127 | BALL_PALM_GAP O1 5.5s 0.19>0.1; BALL_PALM_GAP O1 6.067s 0.116>0.1 | REVIEW E0 H24 |
| lab-s2-pnr-low-man-help | FAIL E1 H178 | BALL_PALM_GAP O3 8.5s 0.126>0.1 | REVIEW E0 H27 |
| lab-s2-pnr-switch | REVIEW E0 H139 | - | REVIEW E0 H29 |
| lab-s2-shallow-cut | FAIL E1 H142 | BALL_PALM_GAP O2 7.167s 0.164>0.1 | REVIEW E0 H10 |
| lab-s2-split | FAIL E1 H139 | BALL_PALM_GAP O2 11.3s 0.174>0.1 | REVIEW E0 H21 |
| lab-s2-wing-pnr-drop-tb | FAIL E1 H186 | TRUNK_INTERPENETRATION O2+X2 4.867s 0.1>0.1 | REVIEW E0 H22 |
| lab-s2-wing-pnr-switch | REVIEW E0 H214 | - | REVIEW E0 H25 |
| lab-s2-zoom-tb | REVIEW E0 H179 | - | REVIEW E0 H24 |

Remaining heuristics on `-v33c` are ACCEL / BODY_YAW_RATE (track-level, from text2play timing), MV_LEG_OVERREACH, MV_PELVIS_POP,
FOOT_SLIDE_GEOM: engineering tolerances for a person to judge (HUMAN: COACH_REVIEW + MOTION_LOOK remain open on all).

## 4. Found, not fixed (pre-existing): cross-play / order-dependent caches
`rig.ts` `trunkCache` (clears at > 50000 entries, global over all plays) + the re-entrant trunk fallback (`inTrunk`), and
motion33 `bmemo`/`fmemo` (size-based clears, `t.toFixed(5)` keys) make a solve depend on what was computed before in the same
process. Observed: the same play hashes differently after a different preceding play. One play per render process (the normal
case) is deterministic (same hash in 3 fresh runs), so masters are not affected; batch tools that solve many plays in one process
(galleries, scans) can differ in the last digits. Suggest: key/clear these caches per play.

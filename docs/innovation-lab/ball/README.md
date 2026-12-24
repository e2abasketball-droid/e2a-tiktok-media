# E2A Innovation Lab - Project 02 Advanced Ball Physics: ball STATE MACHINE + FIBA travel (2026-12-20)

Lab branch `lab/ball`. Read-only tools: they classify and flag, they never edit a play, an engine default or a render.

## Files (`tools/lab/ball/`)
| file | what |
|---|---|
| `ball_state.py` | per-frame state + owner from the play events + engine dump; possession state machine; legality errors; timeline JSON (+ optional MD) |
| `fiba_travel.py` | FIBA art. 25 (2018+) for held-ball segments: standing catch / pivot foot, moving gather, 0-step + 2 steps, dribble start before the pivot lifts / before the 2nd step, throw-in exemption |
| `dump_feet33.mts` + `json_hook.mjs` | per-frame FEET of every ball holder from the V3.3 solved bodies (`athleteV33(...).debug.feet`, the renderer's own code path) |
| `pocket_pass.py` | OPT-IN `--pocket` orientation class (60 deg) for one-hand passes off the dribble to the screener; default = base rule |
| `fixtures_v2.py` | 19 synthetic plays + dumps (+ 4 synthetic feet files) with declared expected FAIL codes (A2's 12 fixtures untouched) |
| `run_ball_v2.py` | `fixtures` (build + check) and `catalog` (23 catalogue plays -> `FINDINGS.md`, `catalog_findings.json`, per-play timelines) |
| `timeline_strip.py` | 2D Pillow timeline strip (state band, ball height, floor contacts, error markers) |
Tests: `tools/tests/test_lab_ball_v2.py` (pytest or unittest).

## Use
```bash
cd template && node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/spain-a-roll.json /tmp/d.json 60 && cd ..
python3 -I tools/lab/ball/ball_state.py --play template/tactical/plays/spain-a-roll.json --dump /tmp/d.json --out /tmp/tl.json --md /tmp/tl.md
# real feet (V3.3 solver; --compile builds V3.3 clips IN MEMORY, the play file is not written):
node --experimental-strip-types --import ./tools/lab/ball/json_hook.mjs tools/lab/ball/dump_feet33.mts template/tactical/plays/spain-a-roll.json /tmp/f.json 30 --compile
python3 -I tools/lab/ball/ball_state.py --play ... --dump /tmp/d.json --feet /tmp/f.json --out /tmp/tl.json
python3 -I tools/lab/ball/run_ball_v2.py fixtures --dir /tmp/fx          # exit 1 if a fixture misbehaves
python3 -I tools/lab/ball/run_ball_v2.py catalog --out /tmp/cat --feet   # ~45 s for 23 plays
python3 -I tools/lab/ball/timeline_strip.py --out strip.png /tmp/cat/horns-rp-a-help.timeline.json --dump /tmp/cat/horns-rp-a-help.dump.json
```
Exit code of `ball_state.py`: 1 if any FAIL.

## States (one per frame, one owner per frame)
HELD, CATCH (first 0.20 s after a pass/rebound arrives), DRIBBLE (phase down/up, floor contact z < 0.25 m, hand side L/R
relative to the body heading), PASS_RELEASE (first 0.10 s), PASS_FLIGHT, SHOT_RELEASE, SHOT_FLIGHT, REBOUND (play event
`reb`), LOOSE, SCORED. Owner = dump `h` (only HELD/CATCH/DRIBBLE have an owner).

## Legality errors and how sure they are (`basis`)
| code | rule | basis |
|---|---|---|
| DOUBLE_DRIBBLE | DRIBBLE after the same player ended a dribble in the same possession (FIBA 24.1.3) | provable (events + dump) |
| TELEPORT / WRONG_RECEIVER / RELEASE_BY_NON_OWNER | owner change without pass / rebound / steal (intercept) / loose recovery | provable |
| RECOVERY_FAR | loose ball gained > 1.0 m from where the ball was | provable (threshold) |
| FLOATING_BALL | owned ball > 0.95 m from the owner's centre | provable (threshold; centre, not hands) |
| DRIBBLE_NO_FLOOR | > 0.75 s without floor contact while moving > 1 m/s, or > 1.6 s at all | provable (threshold) |
| PASS_THROUGH_DEFENDER | pass < 2.3 m high within 0.35 m of an opponent centre (no steal) | provable (threshold; centres, no arms) |
| CATCH_MISS | last flight frame > 0.75 m from the receiver | provable (threshold) |
| PHANTOM_SCORE | made shot whose ball is not at the ring at t1 | provable |
| TRAVEL | see below | feet / bound / heuristic |

### TRAVEL: what is heuristic and what is not
The engine dump has NO feet. Three evidence levels, always written in `basis`:
- **feet** (`--feet`): step = a solved V3.3 foot going unplanted->planted >= 0.15 m from where it lifted; two feet within
  2 frames = one step. Moving gather: the foot on the floor at the gather is the 0-step; > 2 landings with the 3rd by the
  pivot (step-1) foot = TRAVEL. Standing catch: first foot to lift = free foot, the other is the pivot; pivot relanding
  >= 0.25 m away = TRAVEL, 0.15-0.25 m = WARN ("shuffle", solver noise band); pivot lifted before the dribble = TRAVEL.
  Provable **relative to the rendered V3.3 feet**. Caveat: for plays without `"v33": "compile"` (19 of the 23 catalogue
  plays) these are the feet a V3.3 render WOULD draw, not necessarily what an existing (legacy-athlete) video shows.
- **bound** (CoM only): one step cannot move the body centre > 1.7 m; the 0-step adds <= 0.6 m; a pivoting player's
  centre stays within 1.0 m of the catch spot. Exceeding it means a rule was broken under those anatomical assumptions.
- **heuristic** (CoM only): after a moving gather every 0.32 s spent moving (>= 0.5 m/s) on the ground = one step
  (shots/layups: the last 0.30 s is the jump). >= 2.5 steps = TRAVEL, 2.2-2.5 = WARN. A standing holder running > 1.3 m/s
  for > 0.3 s = TRAVEL (heuristic). Standing = centre speed < 0.5 m/s at the catch. Treat as "look at this", not proof.
- Holder out of bounds (|x| > 7.5, y < 0 or y > 28) = throw-in (art. 17): N/A.
Not covered: jump stop vs stride stop nuances when both feet land together on step 2, "rolling" the pivot, travel on the
floor (25.2.3), the shot clock / 3-5-8-24 s rules, hand-ball contact radius (use `learn/tools/ball_contact_audit.mts`).

## Pocket pass (proposal, opt-in)
See `FINDINGS.md`. `pocket_pass.py --pocket` only; without the flag the verdict is the base chest/bounce/overhead rule.

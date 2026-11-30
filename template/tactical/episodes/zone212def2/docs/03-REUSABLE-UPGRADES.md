# HOW TO DEFEND A 2-1-2 ZONE · V2 · 03 Reusable upgrades

Everything below is reusable by any future play. Nothing duplicates an existing module: the engine changes extend the v33 athlete
pipeline (`compile33` → `library33` → `motion33`), and the QA tool sits beside the existing Motion Engine V4 validator.

## E2A_ATHLETIC_LOCOMOTION (engine, opt-in)

Set `"loco5": true` in the play JSON (plus `"v4"` and `athleteRenderer v33` as usual). Without the flag, nothing changes.

| Feature | Where |
|---|---|
| Step rate matched to root speed, step length per movement, first reaction step, lead-foot shuffle | `library33.ts` step planner |
| Low defensive run posture, no stance ↔ run swap | `library33.ts` lean / drop channels |
| Closeout split into sprint + chop, chop faces the target | `compile33.ts` closeout split, `library33.ts` heading + steps |
| Stances `boxout`, `deny` (actions with the same names in the play) | `compile33.ts` stanceAt, `library33.ts` stance table |
| Arm modes `boxout`, `deny` (lane arm from the ball side), `chin`; `brake` intermediate on run → hand transitions | `motion33.ts`, `library33.ts` arm timeline |
| Rebound jump segment `{k:'rebound', t, H}` (1-2 stop, apex at the catch, reach → give → chin, head on the ball) | `library33.ts`, `compile33.ts` |
| Same-foot step merge (no overlapping swings) | `library33.ts` after the step sort |
| Off-ball micro adjustments; `play.loco5calm[id] = [[t0, t1], …]` to keep a player still | `compile33.ts` |

## Spec side: `tactical/specs/_e2a_locomotion.py`

```python
import _e2a_locomotion as LOC
T = LOC.duration("closeout", L=4.2, T=0.9)   # never faster than the kind allows
s = LOC.ease("closeout", u)                  # 0..1 progress with the kind's profile
dt = LOC.reaction("X3", k=2)                 # staggered, deterministic reaction after ball event k
```

Kinds: shuffle, adjust, backpedal, run, closeout, boxout, cut, jog (limits in the module header). Use one kind per move. Pass the
kind to the engine through the action (`closeout`, `boxout`, `deny`) where one exists.

## E2A_MOTION_QA

* `tools/motion/foot_contacts.py` (new): planted intervals per foot, contact drift (min of heel / toe drift while on the floor),
  hip → supporting-ankle reach, touchdown snap (largest one-frame change of a foot's horizontal velocity
  near the floor: catches a swing that lands away from its planted spot), Markdown + JSON report, and `--video` a top-down 1080×1920 foot-contact debug film (footprints
  left cyan / right orange, red above 2 cm, root trails). Input: the dump of `scripts/motion-dump-v4.mts`.
* Existing and unchanged: `tools/motion/motion_validate.py`, `scripts/qc-realism-v33.mts`.

Pipeline used for this episode (copy it for a new play):

```bash
# from template/
python3 tactical/specs/_gen-<play>.py                                         # play JSON + canonical (moves list)
npx tsx scripts/dump-play-frames.mts tactical/plays/<play>.json <frames>.json 120  # root frames for the tactical validator
npx tsx scripts/motion-dump-v4.mts tactical/plays/<play>.json mdump.json 60       # solved skeleton per frame
python3 ../tools/motion/motion_validate.py --dump mdump.json --out mval.json --md mval.md --offset 0
python3 ../tools/motion/foot_contacts.py --dump mdump.json --out feet.json --md feet.md [--video feet.mp4]
```

## E2A_DEFENSIVE_QA

`tools/zone212def_validate.py`: tactical checks for the 2-1-2 defense (positions, coverage, timing "move on the pass, arrive on
the catch", speed and acceleration limits, ball tracking). It now reads the block mark from the play and accepts the `deny` action.
It still validates V1 (fallback 8.1 s).

## Diagnostics kit: `episodes/zone212def2/`

* `_diag-zone212def2.py`: builds diagnostic props (continuous possession with one fixed camera and no graphics; A–E; corner
  rotation; V1 / V2 compare at the same moment and viewpoint). Cameras for the closeout: overhead, side, low three-quarter, feet.
* `_render-diag.sh` (one render at a time; `RES="--height=960"` for half size), `_compare.sh` (stacked V1 / V2 with labels),
  `_render-master.sh`.

## How to reuse on the next play

1. Copy the play spec, import `_e2a_locomotion`, give every move a kind, use `LOC.reaction` for defenders' starts.
2. Add `"loco5": true`. Use the `closeout`, `deny`, `boxout` actions and a `rebound` segment where needed.
3. Run the pipeline above. Gates: motion validator flags, contact drift ≤ 2 cm, reach < 1.0, snap < 4 m/s, tactical validator PASS.
4. Render the continuous-possession diagnostic before any edit or graphics.

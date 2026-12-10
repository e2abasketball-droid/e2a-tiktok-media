# V2 reusable components (implemented and used in Stack Pick-and-Roll Remastered V2)

All opt-in: no engine default changed. Videos that do not use them render identically.

## 1. E2A Compact Screen Recovery — `tactical/specs/screen_recovery.py`
Kinematic on-ball defender that fights over a ball screen and recovers, instead of a hand-drawn waypoint path.
`simulate(ball, screener, x0, t0, t1, t_go, t_set, others=(), **params) -> (track, report)`, integrated at 120 Hz.
States (all from real positions, every step):
1. **track**: guard spot between ball and rim (ball + to_rim × `gap`), perceived with a reaction delay `react`;
2. **recognise**: navigation activates only when the body is within `r_body + nav_on` of a SET screener;
3. **contact delay**: body contact with the screener caps speed at `v_fight` for `delay` s (0.3–0.6 s);
4. **compact navigation over the top**: waypoint on the ball side of the screener, just past him, until the defender is past;
5. **re-acceleration**: limited acceleration `acc`, deceleration `dec`, turn rate `turn`, max speed `vmax`;
6. **rear-hip pressure (Dynamic Pursuit Target)**: target = ball − heading × `trail` + rim-side normal × `side`, recomputed
   every step from the ball handler (moving target, never a fixed spot).
Hard projection keeps the defender outside the screener, the ball handler (`o1_min`) and any `others` bodies.
`measure(def_track, ball, screener, t_bump, t_dec, t_a, t_b)`: centre-to-centre metrics used by the comparison tool.
Used by `_gen-stack-r.py` (`STKR_RECOVERY=B|C`, default C; `STKR_REC_JSON` overrides params; `STKR_OUT` writes elsewhere).

## 2. Recovery comparison — `tools/stkr_recovery_compare.py`
Same offence, three defences (A = V1 path, B = compact, C = competitive trailing). Markdown/JSON table + `--png` top-down
trajectories (rim at the top, same orientation as the overhead shot). Data in `v2data/`.

## 3. Validator additions — `tools/stkr_validate.py` (60 checks, 5 new for X1)
Max O1–X1 separation ≤ 2.3 m; separation at the decision 0.8–1.7 m; time over 2 m ≤ 0.4 s; never through the screener
(≥ 0.58 m centre-to-centre); frozen while O1 moves ≤ 0.25 s.

## 4. E2A Advanced Tactical Graphics — `src/t3d/advfx3d.tsx` (overlays in `ov3`)
Computed every frame from the real tracks and ball (survive slow motion, freezes, rewinds).
- `separation {a, b, meters?}`: Dynamic Defensive Separation, thin trimmed line + live centre-to-centre metres.
- `spaceReveal {player, defenders, minFree, maxR}`: Dynamic Space Reveal V3, sized by the real nearest-defender distance,
  invisible while a defender is within `minFree`.
- `corridor {src, dst, dstT, defenders, t1}`: Dynamic Passing Corridor, width from the real clearance of the lane,
  hidden when closed, gone once the pass is thrown.
- `ballTrail {len}`: thin ball flight trail from the real ball positions.
- `focusArc {player, targets}`: Defensive Responsibility Arc. Shows the defender's ASSIGNMENT from play data, with a 0.3 s
  turn when it changes. It is not gaze or eye tracking and must never be labelled as such.

## 5. Tag labels — `src/t3d/screen3d.tsx` (`pin` tones `tag` / `tagRed`)
Discreet translucent navy box, white text, gold (or red) left border and leader. Used for BALL HANDLER / SCREENER / SHOOTER,
ROLL TO THE RIM / SHOOTING THREAT, FIGHTS OVER, SHOOTER'S DEFENDER. `dy` moves a tag below its player when two tags would touch.

## 6. Editing rules made standard in `_gen-stkr-reel-v2.py`
- Camera fits include the rim AND the backboard top (`RIMB`) with SAFE top 0.25: titles (y 120) never cover the backboard.
- Read A must end (score shown) before the read-B line starts (assert), so no read-B label or subtitle overlaps read A.
- Comparison: same frame, same camera, only defender ring + assignment arc, threat ring + space, corridor.
- Ending: question over the comparison, CTA over the action, logo 1.0 s.
- Audio: `_audio-stkr2.sh`, same take and chain as V1 (0 credits), music drop on the V2 read-A cut, −14 LUFS, TP −1.5 limiter.

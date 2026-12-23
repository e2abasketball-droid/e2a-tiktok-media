# BOX HANDOFF INTO BACK SCREEN: animation log

Engine: Remotion + three.js Tactical3D, v33 athletes (`athleteRenderer: v33`), env cinema, V3.3 compiled motion (`v33: 'compile'`, `v4: true`, `realism: 3`).

| Moment | Primitive (file) | Notes |
|---|---|---|
| All movement | `run()` trapezoid speed profile + `smooth`/`soften`/`smooth_win` (`specs/_gen-bhbs.py`) | game pace, accel/decel limits |
| Turns | `turnSteps` (opt-in) | hips never rotate over locked feet |
| Screens 1-3 + back screen | screenTag marks + `fight()` fight-through, `screen_recovery` | contact bumps, chase routes |
| Defensive recovery | `specs/def_recovery.py` (Defensive Recovery V3, `DR.recover`, `DR.alive`) | alive stances, help, late X5 |
| First pass + catch | target-aware pass, `catchV2: 2`, `squareUp` | O1 hips/feet square to O4 |
| Handoff | stationary holder (`tools/e2a_ball_control.py` STATIONARY_HOLDER), exchange 0.16 s | holder never walks with the ball |
| O1 live dribble | dribbleRun (V3.3) | pick-up 0.3 s before the lob |
| Lob | pass event, arc 3.55 m, flight 0.62 s | high pass, not alley-oop |
| Dunk | NEW opt-in `layup.dunk: true`: V4 running layup gather (2 steps) + `src/tactical/play.ts` dunk flight (`DUNK_DZ`, horizontal ease-out + vertical ease-in) + `realism-v3-3/motion33.ts` `dunkRel`/hand rides the ball through the ring | default behaviour of every other play unchanged |
| Made ball | after the dunk the ball drops through the net, drifts away from the dunker, bounces | net snap from `Court3D` on t1 |
| Cameras | `_gen-bhbs-cams.py` (tactical pitch 14 / player-level pitch 74 keyed / broadcast yaw 60 pitch 62), reel `_gen-bhbs-reel.py` (`mcam`, `cam`) | same simulation for all |

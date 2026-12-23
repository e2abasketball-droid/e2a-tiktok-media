# Ball V2 · possession state machine, ball physics, hand contact and physical judge

Status: experimental, opt-in. Nothing here changes a play file, an engine default or a published video. No sound of any kind.
Code: `tools/gev2/ball/` (Python, numpy), `template/src/gev2/ball/net.ts` (pure TypeScript). Tests: `tools/tests/test_gev2_ball.py`.
Input and output: `e2a.anim/v1` (see `CONTRACTS.md`). The play JSON stays the only basketball truth: same passer, same receiver, same
order; a time only changes when physics makes it impossible, and then it is written in the report and flagged by the judge.

## 1. Commands
```
# refit of one baked clip (0.5 to 0.8 s measured): ball path, state, holder, spin, small arm correction, report
python3 tools/gev2/ball/refit.py --play template/tactical/plays/<id>.json --anim <id>.v33.anim.json --out <id>.v33b.anim.json --report r.json
        [--wrist 0.08] [--dribble-wrist 0.14] [--rhythm natural|authored|file] [--keep-arms] [--one-grip]
# judge, any engine; exit code 1 when there is an ERROR
python3 tools/gev2/ball/validate.py <id>.anim.json --play <play>.json [--json out.json] [--quiet]
# look at it: 2D strips (2 s), one row per file; --hands = close-up of the hands on the ball
python3 tools/gev2/ball/strip.py before.anim.json after.anim.json --out s.png [--t0 --t1 --cells --who O1] [--hands]
# synthetic clips (stick bodies, exact physics) used by the tests
python3 tools/gev2/ball/puppet.py --out DIR [--strip] [--only crossover,pivot]
# laboratory of hands and ball (V2.1): scenario -> play with eight tests, figures per ball state, real light mesh with a camera that follows him
python3 tools/gev2/ball/lab.py play
python3 tools/gev2/ball/lab.py table a.anim.json [b.anim.json ...]
python3 tools/gev2/ball/lab.py strip a.anim.json b.anim.json --who O1 --times 1.4,1.5,1.7 --views 0,90 --labels V2,V2.1 --out s.jpg
# net and ring parameters per frame, for Blender
python3 tools/gev2/ball/net.py <id>.v33b.anim.json --out net.json
python3 -m pytest -q tools/tests/test_gev2_ball.py          # 77 tests, about 7 s
```

## 2. Modules
| file | what it does |
|---|---|
| `common.py` | constants, palms, body capsules, ring / glass distances, arm IK, spreading of baked arm jumps |
| `states.py` | the state machine: table of states, entry / exit conditions, allowed transitions, checker, labeller for files without states |
| `dribble.py` | bounce solver: push, free flight, floor, free flight, hand contact; styles low / normal / speed / hesitation, crossover, between, behind |
| `passes.py` | chest, bounce, lateral, overhead, skip, outlet, pocket, corner, lob, hand-off, moving receiver; feasibility and lane margin |
| `shot.py` | jump shot, floater, hook, layup (over the ring or off the glass), misses, rebound into the rebounder's hands, loose ball |
| `net.py`, `net.ts` | the same deterministic net and ring reaction in Python and TypeScript (difference below 1e-9, tested) |
| `refit.py` | puts all of it on a baked clip and moves the arms a little so that the palms are on the ball |
| `validate.py` | the judge |
| `strip.py`, `puppet.py` | strips, synthetic scenes |

## 3. State machine
Exactly one state per frame. Owner only in the states marked with *.

| state | enters when | may go to |
|---|---|---|
| none | no hand on a live ball | controlled, reception, dribble_down, rebound, rim, board, dead |
| controlled * | palm of the owner on the ball | dribble_down, pass, shot, reception (hand-off), none, dead |
| dribble_down * | the ball goes down from the owner's hand | dribble_up, controlled, pass, none |
| dribble_up * | floor contact of a dribble | dribble_down, controlled, pass, shot, none |
| pass | left the hands of a passer | reception, none, rim, board, dead |
| reception * | palm of the catcher on an arriving ball (first 0.15 s) | controlled, dribble_down, pass, shot, none |
| shot | left the hand of a shooter | rim, board, dead (make), none, rebound |
| rim / board | ball surface on iron / glass | each other, shot, none, rebound, dead |
| rebound | free ball after iron or glass, a catcher under it | controlled, reception, none, rim, board, dead |
| dead | after a make or a whistle | controlled, reception |

## 4. Physics used
| | value |
|---|---|
| ball / gravity / air | radius 0.121 m; 9.81 m/s2; no drag, no Magnus force. With air (Cd 0.5) the path between the same two points in the same time would differ by up to 12 cm in the 6.2 m shot of hammer, 19 cm in the 8.2 m skip pass of lab-lm-right-v4 and 0.3 cm in a layup (computed) |
| dribble | restitution 0.76-0.82 (goal 0.79), hand on the ball 30-45 % of the cycle, 90 % of the horizontal speed kept at the floor |
| pass | 7-16 m/s for real throws; slower authored ones are kept and reported ("floats", with the time a real one would take); bounce pass: floor at about 2/3 when the time allows it, restitution 0.80, 65 % of the horizontal speed kept; backspin 1.4-2.4 Hz |
| shot | release 47-56 deg, backspin 2.1 Hz (floater 1.6, hook 1.4, layup 0.8); the ring must be cleared by the whole ball |
| iron / glass | restitution 0.60 / 0.70, tangential speed kept 72 % / 85-90 % |
| palm to ball | 1.2 cm between the palm point of the rig and the ball surface = contact. The palm is `common.hands()`; `Anim.joints()['palmL']` is the finger TIP |

## 5. What the refit does
1. Reads who has the ball from the play and where the hands are from the file. The hands decide the rhythm: a dribble keeps the floor
   contacts of the file, stretched so that the last catch falls on the authored end; a ball that rested in the hand gets its missing
   bounce (reported). If that pick-up is a travel on the solved feet, the pick-up of the baked motion is tried and kept when it is legal.
2. Solves every free flight exactly, from hand to hand. Release and catch points move a few cm along the flight so that hand and ball
   share their speed, never out of the reach of the arm.
3. A dribble that would cross a leg or a foot moves sideways (up to 14 cm, up to 26 cm only while it would still be inside a leg).
4. An authored flight that is not possible (a 0.40 s layup that never gets over the ring) takes the shortest time that is. Never silent.
5. Arms: two-bone IK of the arms that touch the ball. The palm turns to the ball by forearm rotation inside the human range (-20 to
   200 deg from supine) and a wrist swing; one-frame arm jumps of the baked motion are spread; hands stay out of the own head and trunk
   (fingers that would cross the face turn about the palm normal). At a catch ball and hands go on with half of the closing speed.
6. Hands, forearms and upper arms of everybody WITHOUT the ball stay 1.2 cm off it (`clear_others`): a contest or a reaching hand comes
   close, never through the ball. The report lists who was moved and how far (`hands_off_the_ball`).
7. Writes `ball.pos`, `.spin`, `.holder`, `.flight`, `.state` and `extra.ball`:
   `events` [{k: bounce release catch make board rim floor body, t, who, p, v}], `touch` (which hand), `retimed`, `net` {t, v}.
   A dunk adds `{k: hang, t, t1, who, p}`: hands on the ring from t to t1. `netResponse` (net.py and net.ts, same numbers) lets the ring give 3 cm and swing back.

## 6. The judge
| code | ERROR when | WARN when |
|---|---|---|
| GRAVITY | free flight off 9.81 by more than 1.5 m/s2, sideways above 6 m/s2, or 2.5 cm off its arc | 0.5 / 2.5 / 1.0 cm |
| FROZEN, TELEPORT | the ball stands still in the air; 40 cm in a frame, or an impossible speed change | |
| PENETRATION | 2.5 cm into floor, ring or glass; 5 cm into a body | 1.0 / 2.0 cm |
| HAND_CONTACT | "controlled" with the palm 7 cm away for 3 frames | 3.5 cm |
| RELEASE, CATCH, SNAP | palm 10 cm from the flight arc; speed jump of 9 m/s in the frame of the release | 5 cm; 5.5 m/s |
| RHYTHM, RESTITUTION | period outside 0.30-1.10 s; restitution outside 0.60-0.95 | restitution outside 0.70-0.86 |
| BOUNCE_ON_AIR, BOUNCE_HEIGHT | the ball turns up without a floor; a loose ball bounces higher than before | |
| DOUBLE_DRIBBLE, CARRY, TRAVEL | dribble after a pick-up; hand under the ball; FIBA art. 25 on the solved feet (`tools/lab/ball/fiba_travel.py`) | doubtful |
| HOOP | a make that does not cross the ring from above and inside | entry angle out of the usual range |
| STATE, EVENT | frame without state, illegal transition, wrong owner; passer, receiver or time different from the play by more than 0.05 s | a change reported by the refit |

Tests: 15 legal scenes (standing, low, running dribble, crossover, between the legs, behind the back, hesitation, jump stop, legal pivot,
hand-off, jump shot, miss, rebound, glass, skip pass) and a give-and-go give no ERROR. 21 defects injected one by one into clean clips are all
caught with the right code: low gravity, ball stopped in the air, teleport, not a number, ball through the floor, ball / release / catch away
from the hand, double dribble, pivot foot moved, three steps, make beside the ring, flat layup through the iron, pass through a defender,
bounce in the air, energy gained at the floor, loose ball bouncing higher, snap out of a still hand, owner jump and missing state, wrong
receiver and late pass, ball into the glass. CARRY has no injected test (it fires twice on the real zo-main).

## 7. Before / after, five benchmark plays (V3.3 bake -> refit, 60 fps, same judge)
| | spain-a-roll-ss | hammer-a-skip-ss | zo-main | e2al9-iso | lab-lm-right-v4 |
|---|---|---|---|---|---|
| judge, errors / warnings | 8/6 -> **0/1** | 7/4 -> **0/0** | 13/13 -> **0/1** | 10/4 -> **1/1** | 6/5 -> **0/0** |
| free flight, mean error of gravity (m/s2) | 1.94 -> 0.00 | 1.40 -> 0.00 | 1.32 -> 0.00 | 2.21 -> 0.00 | 0.51 -> 0.00 |
| free flight, largest sideways acceleration (m/s2) | 22.1 -> 0.0 | 19.3 -> 0.0 | 16.1 -> 0.0 | 24.1 -> 0.0 | 14.8 -> 0.0 |
| free flight, largest distance to its arc (cm) | 11.5 -> 0.0 | 10.8 -> 0.0 | 5.5 -> 0.0 | 6.0 -> 0.0 | 0.6 -> 0.0 |
| palm gap while controlled, 95 % / max (cm, 1.2 = contact) | 2.3/3.3 -> 1.2/1.2 | 2.0/3.5 -> 1.2/1.2 | 2.7/3.4 -> 1.2/1.2 | 2.7/3.1 -> 1.2/1.2 | 2.2/3.5 -> 1.2/1.2 |
| bounces, frequency (Hz) | 4, 2.05 -> 4, 2.05 | 4, 2.61 -> 4, 2.61 | 8, 1.74 -> 11, 2.40 | 3, 1.99 -> 4, 2.28 | 4, 1.96 -> 5, 2.19 |
| restitution | 0.83-0.90 -> 0.77-0.79 | 0.80-0.88 -> 0.77-0.79 | 0.80-0.90 -> 0.76-0.81 | 0.80-0.90 -> 0.76-0.79 | 0.87-0.91 -> 0.76-0.77 |
| hand on the ball, share of the cycle | 0.34-0.42 -> 0.36-0.42 | 0.29-0.44 -> 0.33-0.40 | 0.30-0.71 -> 0.27-0.38 | 0.10-0.29 -> 0.30-0.33 | 0.26-0.38 -> 0.31-0.36 |
| release distance (cm) | 1.2-2.7 -> 1.2-1.8 | 2.2-2.8 -> 1.2 | 2.8 -> 1.2-1.4 | 2.7 -> 3.4 | 1.2 -> 1.2 |
| catch distance (cm) | 1.2 -> 1.2 | 1.2 -> 1.2 | 1.2 -> 1.2 | no catch | 1.2 -> 1.2 |
| largest speed jump at a release (m/s in a frame) | 6.0 -> 2.2 | 8.1 -> 3.5 | 12.5 -> 2.9 | 0.5 -> 1.8 | 5.2 -> 3.2 |
| ball into the ring (cm) | 9.8 -> 0 | 0 -> 0 | 6.6 -> 0 | 9.9 -> 0 | 0 -> 0 |
| ball into a body (cm) | 0.3 -> 0 | 0.9 -> 0 | 9.2 -> 1.1 | 0 -> 0 | 0 -> 0 |
| fastest ball (m/s) | 8.4 -> 8.8 | 10.8 -> 10.6 | **31.9** -> 10.4 | 8.0 -> 9.5 | 10.4 -> 10.2 |
| arm joints, speed jumps above 4 m/s per frame | 34 -> 10 | 46 -> 19 | 31 -> 17 | 18 -> 8 | 34 -> 6 |
| hand turns above 25 deg per frame (largest) | 8 (52) -> 1 (26) | 15 (54) -> 0 (22) | 10 (107) -> 1 (30) | 8 (150) -> 0 (19) | 9 (170) -> 0 (23) |
| back of the hand to the ball, frames of contact | 9 of 105 -> 0 | 15 of 108 -> 0 | 21 of 238 -> 0 | 69 of 249 -> 0 | 31 of 435 -> 0 |
| own hand or forearm deeper than 2 cm in the own head / trunk, frames | 1 -> 1 | 0 -> 0 | 5 -> 0 | 0 -> 0 | 4 -> 0 |
| wrist correction while on the ball, median / 95 % / max (cm) | 3.9 / 7.7 / 8.7 | 4.3 / 7.8 / 9.2 | 4.8 / 11.7 / 25.1 | 3.4 / 8.0 / 9.7 | 4.3 / 7.2 / 10.8 |

The zeros of the free flight are by construction (flights are solved, not filtered); the hands, bodies and jumps are measured results.
The remaining error of e2al9-iso is a travel of the baked feet: pick-up 2.75 s, the pivot foot lands again 0.4 m away at 3.20 s.

The 25 cm of zo-main are at 2.27 s, where the baked arm itself jumps (24 m/s in one frame); 18 % of its contact frames are above 8 cm.

With the improved body motion `m2` as input (files of 23 Dec, 02:01 UTC, still being changed by the motion engine): 10/4 -> 0/1,
8/3 -> 0/0, 20/12 -> 0/1, 11/4 -> 1/1, 6/6 -> 0/0. The one error is a travel that the feet of `m2` already have in e2al9-iso.

Fifteen more plays, not tuned one by one (V3.3 bake, errors / warnings):
chicago-a-take 18/3 -> 0/1, chicago-v3-trail-drive-ss 14/8 -> 0/2, gortat2-b-kick 29/2 -> 0/3, horns-rp-a-help-gf-ss 17/10 -> 0/2, e2al12-g1 2/3 -> 0/2,
reb2-ready 2/0 -> 0/0, bhbs 7/6 -> 1/2, bsts-v3 6/8 -> 1/1, e2al12-c9-reb 10/6 -> 1/2, e2al2-reb 4/2 -> 1/1, e2al20-m-nohelp 16/4 -> 1/1,
e2al12-c6-shot 4/3 -> 2/1, e2al2-m-nobox 5/2 -> 2/2, e2al41-dho 13/9 -> 2/0, pistol-a-under-ss 23/2 -> 1/3. In total 170 -> 12 errors; 8 of the
12 are travels of the baked feet, the other 4 are ball penetrations (bhbs, e2al12-c6-shot, e2al2-m-nobox, pistol-a-under-ss).

## 8. Impossible or doubtful events of the five plays
| play | time | event | why | used |
|---|---|---|---|---|
| spain-a-roll-ss | 3.25 s | layup O5, 0.40 s | tops out 7 cm above the ring plane, ball 9 cm through the front of the ring | 0.53 s, arrives 3.78 s |
| zo-main | 6.21 s | layup O3, 0.40 s | 9 cm above the ring plane, 6 cm through the ring | 0.50 s, arrives 6.71 s |
| e2al9-iso | 3.80 s | layup O2, 0.40 s | released 0.4 m beside the ring centre: 9 cm above the plane, 12 cm through the ring | 0.76 s, 82 deg, arrives 4.56 s |
| e2al9-iso | 2.75-3.80 s | O2 holds the ball 1.05 s on a drive | travel on the solved feet | not changed (feet belong to the motion engine) |
| hammer-a-skip-ss | 3.10 s | jump shot O2, 1.10 s | 46 deg release; flat entry (41 deg) | 1.11 s, 47 deg |
| zo-main | 1.46 and 3.58 s | O1 rests the ball 0.88 and 0.84 s in his hand and goes on dribbling | carry | one bounce added in each |
| zo-main | 5.07 s | bounce pass O1 to O3 | passes 2 cm from the left hand of X3 and bounces at 48 % of the way (2/3 is usual) | not changed |

Proposal for new plays: layups from in front of the ring 0.50-0.55 s, from beside it off the glass, 1.12 s or more for a mid-range shot.

### What the bodies do for the ball (wave 2)
- A probing handler (below 1.2 m/s) sits lower, so his dribble is lower too, and the ball stays beside his hip (0.39 to 0.54 m from the pelvis,
  measured by `motion/behaviour.py`) except where his own leg passes. A change of hands stays in front of him.
- The shooting arm stays up for 0.55 s after the release and the wrist breaks down: the hand no longer stops dead in the frame after the shot.
- `motion/handpose.py` runs after the refit and reads `ball.state`: `grip` on the ball, `open` for a receiver, a contest and after a pass,
  `flick` after a shot, `fist` for a screener and a sprint (`CONTRACTS.md` 1b).

### The lob (wave 4)
A pass event with `"lob": true` (scenario: `"lob": true, "arc": 3.5, "speed": 4.45`) is thrown from above the head, about 2.0 m, over the defender in between, and caught in the air: `behave.lob_release` (the ball goes
where the palms are), `behave.tall` (the receiver pushes off for 9 frames, flies like a thrown body, lands on the foot his next move needs). The play gate checks the time of flight (0.8 to 1.1 s) instead of the speed.

| `gev2-spain` / `gev2-spain-dunk` | before | now |
|---|---|---|
| in the air (s), highest point (m) | 0.58, 2.07 | 1.03, 3.54 |
| height where it passes X5 (m), his hand there (m) | at his hands | 2.97 / 2.91, about 2.0 |
| caught at (m) | the chest | 2.48 / 2.47, in the jump |

Rejected: 0.95 s of flight (too low over X5), a smooth hop instead of a real jump, the hands lifted by the full offset (the ball was 10 cm off the palms).

## 9. Using it in the renderer
Position, spin and net are read per frame, in any order:
`const ev = anim.extra.ball.events; const r = netResponse(t, ballPosAt(t), ev); const p = netPoint(row, strand, t, r);` (play space, metres;
three.js = x, z, -y). `r.rim` moves the ring. `ball.spin` is a world quaternion per frame. A clip that was retimed must keep running after
the authored `t1`: use `extra.ball.retimed` for cuts that wait for the ball to go in.

## 9b. V2.1: the dribble of a person
Default since V2.1 (`--rhythm natural`); `--rhythm authored` gives the ball and the arms of V2. All of it is seeded by the play: same input, same file.
| what | how | where |
|---|---|---|
| rhythm | control 0.56 s, change of hands 0.36 s, long 0.60 s on a drive, each +-7 % (seeded). As many bounces as fit best between the first and the last touch of the play, never less than 0.335 s | `dribble.py: tempo, plan_natural` |
| place and height | in front of the shoulder and 0.20 m to the side of it, waist high; ahead of him when he runs; a change of hands 20 % lower; never farther than 90 % of the arm | `refit.py: natural` |
| arm | the whole arm is led from touch to touch: palm over the ball, elbow back and down, the hand turned about its own palm until the fingers lie along the forearm. The baked arm comes back before the last catch | `refit.py: lead`, `common.py: arm_ik(pole_to, ease)` |
| wrist | bends 28 deg after the push, opens 9 deg while it waits | `refit.py: wrists` |
| spin | set by the hand: 0.55 to 1.05 turns a second of backspin; the floor adds what its friction gives (1.5 dv / R); in the hand the ball turns with the hand | `refit.py` |
| floor | the engine draws two pieces of free fall that meet at the exact time of the contact (`extra.ball.events`), and flattens the ball 0.65 % per m/s, 4.5 % at most, for 11 ms before and after, with the ball on the floor | `anim.ts: ballAt, squashAt`, `World.ts` |
| after a lob | the ball stays at least 13 cm over the base of the skull until the finish, elbows out | `handpose.py: keep_high` |
| last word | life and contacts may move an arm after the refit: the palms are put back on the ball | `handpose.py: palms_back` |

Laboratory play `gev2-lab-ball` (15.6 s, one handler, one defender; `play.gev2.tests` has the times): STATIC 0.00, WALK 2.50, RUN 4.80, SHIELD 7.25,
CROSSOVER 9.80 (three changes of hands), DRIVE 11.30, GATHER 13.18, SHOT 13.56. Build: `ball/lab.py play` (never `scenario.py` alone: hand, changes and shield are in the
`lab` block of the scenario). Measured with `ball/lab.py table` on the final file, V2 -> V2.1:
| | gev2-lab-ball | gev2-iso | gev2-rotation | gev2-spain |
|---|---|---|---|---|
| judge, errors / warnings | 0/1 -> 0/0 | 0/0 -> 0/0 | 0/1 -> 0/1 | 0/3 -> 0/1 |
| dribble, wrist angle, median / 95 % (deg) | 65/71 -> 17/42 | 67/71 -> 17/44 | 61/70 -> 22/41 | 66/70 -> 17/37 |
| dribble, palm to surface, 95 % / max (cm) | 1.2/2.7 -> 1.2/4.6 | 3.1/3.3 -> 1.2/1.2 | 1.7/1.9 -> 1.2/1.2 | 1.2/1.3 -> 1.2/1.2 |
| spin between push and touch, median / 95 % (deg/s) | 440/1844 -> 252/384 | 510/1615 -> 184/343 | 757/1734 -> 216/263 | 111/1810 -> 297/376 |
| two-hand hold, wrist angle, median / 95 % (deg) | 66/72 -> 59/70 | 65/70 -> 55/69 | 67/71 -> 67/71 | 68/75 -> 61/72 |

The last line of that table is the first round of V2.1; the grip of section 9c replaced it.

The ball touches the floor in the file and in the picture (measured in a still: 190 px high, 200 px wide, lowest row on the boards), but the shadow map leaves a lit
crescent under it, so it can still look as if it floated. `Court.tsx` darkens the floor under the shoes and the bodies, not under the ball: that term is missing.

Tests: `tools/tests/test_gev2_hands.py`.

## 9c. V2.1: the ball in both hands
Default (`refit.py --one-grip` gives the clamp of V2). Everything is in `refit.py: two_hands`, one function for all holds of a player: which hands are on the ball, the grip, the
elbows, and the ways of the hands before and after.
| what | how | constant |
|---|---|---|
| grip | palms beside the ball, turned until the forearm runs along the hand (7 deg into the ball; the hand of the rig adds 14), never more than 7 deg in front of the exact side | `GRIP`, `LEAN`, `TOBALL` |
| elbows | hang beside the ribs with the ball at hip, chest or chin; ahead and outside with the ball over the head | `HOLD_ELBOW` |
| gather | the hand of the dribble turns from the top to the side in 0.20 s; the other one sets out 0.15 s before the last touch and arrives 0.08 to 0.25 s after it, when the ball no longer shoots up, at 4.2 m/s at most | `two_hands` |
| lift | between a dribble and a shot the ball goes up later than in the bake, before an overhead pass earlier | `EARLY`, `LATE` |
| catch | the ball is met further out (17 % of the closing speed times 0.26 s, at 90 % of the arm at most) and taken in; both hands wait there from 0.1 s before, open 4.5 cm wider, and already come back with the ball when it arrives | `CATCH`, `REACH` |
| pass | in the last 0.17 s the palms come behind the ball; after it both hands go on as they went, the arms stretch out after the ball and stay 0.24 s, palms turned down and out (a hand never pulls back in the frame after the release) | `PUSH`, `FOLLOWS` |
| short arm | the collarbone turns up to 18 deg towards a ball that the straight arm does not reach (changes of hands, passes) | `STRETCH` |
| clothes | `motion/clearance.py` never moves a hand that is on the ball (the file says which: `extra.ball.touch`): the elbow swings about the line shoulder - wrist, 42 deg at most | `SWING` |

A flat palm exactly beside the ball costs 35 deg of wrist with this rig (shoulders 0.40 m apart, ball 0.24 m, 14 deg of the hand itself). A palm that lies well behind the ball
and a wrist under 35 deg exclude each other: the grip chooses the side of the ball, the push of a pass chooses the back of it.

Not solved: the hold in the air before a two-hand dunk keeps the grip of `motion/dunk.py`; the trunk of a change of hands is still upright; the head does not follow the ball into the hands.

## 10. Known defects
- The lob leaves the hands of O1 with 8 cm between palm and ball (WARN). X5 has his hand all the way up 0.1 s after the ball has passed.
- After wave 2 (bodies of `MOTION_V2.md` section 6, `python3 tools/gev2/bodies.py --all`) the ten benchmark plays have 1 ERROR, the travel of
  e2al9 O2 at 0.0 s, against 3 before (gone: spain and zone23). See the table there for the twelve plays that were not used while building.
- The wrist correction is above the 8 cm guide where a dribble had to leave the legs or where the baked hands were far from the ball
  (table above; up to 31 cm in three of the extra plays). It is smooth, but the elbow can look high for 2 or 3 frames.
- The refit alone leaves the shooting hand dead in one frame after the release (hammer O2, 3.10 s: from 5.4 to 0.3 m/s), as in the baked
  motion. The follow-through comes from `motion/behave.py`, so a V3.3 bake that only went through the refit still has none.
- zo-main O3, 6.03 s and spain O5, 3.10 s: one frame each with a hand turn of 30 and 26 deg.
- Fingers follow the ball only with a simple curl; the dribbling hand looks a little like a claw in the close-ups.
- Dunks: only the two-hand dunk (`"dunk": true, "hands": 2` in the layup event, `motion/dunk.py`) has its own body and ball. The ball stays in both palms until it is under the ring plane,
  then falls with the speed of the push. Any other `dunk` is still solved as a layup off the glass (bhbs, 8.29 s: ball 6.8 cm into the ring, 0.3 s later than authored).
- A shot straight out of a live dribble whose baked arms fall before the release leaves the hands 5 to 10 cm off the ball in its last frame
  (pistol-a-under-ss, 3.73 s).
- A rebounder who waits exactly under the ring makes the ball cross the iron (e2al12-c6-shot, 5.45 s: 5.9 cm, reported).
- Passes through a body are reported, not bent (e2al12-c9-reb, 5.71 s: 3 cm through the head of O3).
- Players who overlap in the bake keep the ball inside the other body (e2al2-m-nobox, 3.72 s: 14.8 cm into the thigh of X3, 15.0 before);
  a dribble beside a defender's hand can touch it (pistol-a-under-ss, 0.65 s: 5.2 cm).
- The judge measures the body with capsules, not with the skinned mesh. No air in the flights (see section 4).

## 11. Next
1. Bake layup times of 0.50 s or more in the play generator, so that nothing has to be retimed (validator rule: ring clearance).
2. Motion engine: read `extra.ball` (floor and hand times) and drive the arms from them, so that the correction goes under 8 cm.
3. One-hand dunks, tip-ins, deflections and steals as states with their own solver; finger contact on the ball surface.
4. Run `validate.py` on every play before a render, as a gate beside the FIBA and spacing validators.

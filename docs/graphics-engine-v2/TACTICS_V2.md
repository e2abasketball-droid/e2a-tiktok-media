# Tactics V2: scenario engine, reactive defence, tactical intelligence

Status: experimental, opt-in (2026-12-23). No existing play, engine default or document was changed. Code: `tools/gev2/tactics/`.
Every number below comes from the scripts in this folder; what was only judged by eye says so.

```
scenarios/<id>.json   what the offence wants, who guards whom, which coverage          (30-50 lines, written by a person or by Claude)
   |  scenario.py      offence tracks -> screens.py (spot, shoulder) -> defense.py (five defenders react) -> repeat until it is stable
   v
template/tactical/plays/<id>.json            normal engine play (tracks, ball, actions, marks) + "gev2" block (teaches, key moments, coverage)
   |  intel.py                                -> <id>.intel.json    events for the visual effects, measured on the final positions
   |  strip.py                                -> top-down contact sheet / GIF for the coach's eye
   `  scripts/gev2-bake-v33.mts               -> V3.3 animation
```

| file | what it does |
|---|---|
| `geo.py` | court, vectors, run planner (uses `tools/lab/motion/feasible.py`), height of the ball and of the arms |
| `defense.py` | reactive defence, man to man and 2-3 zone |
| `screens.py` | spot and angle of a screen, path of the user (shoulder to hip), legality check on any play |
| `spacing.py` | distances, corners, lane, driving lane, passing lines in 3D, cuts; warnings with times |
| `scenario.py` | spec -> play + validation report |
| `intel.py` | play -> events for effects; `verify()` measures them a second time |
| `strip.py` | top-down strips and GIF |
| `scenarios/*.json` | the five benchmark scenarios |

## 1. Commands
```bash
python3 tools/gev2/tactics/scenario.py gev2-spain            # build + validate (no name = all; -v shows the iterations; --out DIR)
python3 tools/gev2/tactics/intel.py gev2-spain               # writes gev2-spain.intel.json next to the play (--out DIR for other plays)
python3 tools/gev2/tactics/strip.py gev2-spain --intel --gif  # /tmp/gev2/out/tactics/gev2-spain.jpg and .gif
cd template && node --experimental-strip-types --no-warnings scripts/test-play.mts tactical/plays/gev2-spain.json
cd template && node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs \
   scripts/gev2-bake-v33.mts tactical/plays/gev2-spain.json /tmp/gev2/anim/gev2-spain.v33.anim.json 60
python3 -m pytest -q tools/tests/test_gev2_tactics.py         # 56 tests, about 17 s
```

## 2. Writing a scenario
Metres, hoop at (0, 1.575), y grows toward half court. Seen by the coach (basket up) engine +x is on the LEFT.

```json
{"id": "my-pnr", "title": "Middle ball screen against the drop", "concept": "pick-and-roll", "duration": 6.4, "ball": "O1", "live": true,
 "teaches": "one sentence", "target": "what the viewer must see",
 "offence": {"O1": {"at": [0.3, 9.3], "role": "Ball handler"}, "O5": {"at": [-2.6, 5.9]}, "O2": {"at": [-6.3, 5.6]}, "O3": {"at": [6.85, 1.35]}, "O4": {"at": [-6.85, 1.35]}},
 "defence": {"X1": {"guards": "O1"}, "X5": {"guards": "O5"}, "X2": {"guards": "O2"}, "X3": {"guards": "O3"}, "X4": {"guards": "O4"}},
 "coverage": {"scheme": "man", "ball_screen": "drop", "on_ball": "over"},
 "actions": [
  {"id": "pnr", "who": "O5", "do": "screen", "kind": "ball", "on": "X1", "for": "O1", "near": [-0.5, 8.1], "via": [[-1.9, 7.2]], "start": 0.35, "leave": "use.shoulder+0.3"},
  {"id": "use", "who": "O1", "do": "use", "screen": "pnr", "start": "pnr.set+0.22", "path": [[-2.2, 7.5, 3.6], [-2.6, 6.6]], "pace": 4.2},
  {"id": "roll", "who": "O5", "do": "roll", "start": "use.shoulder+0.3", "path": [[0.6, 6.0], [0.8, 4.4, null, "catch"]], "pace": 4.6}],
 "expect": [{"order": ["pnr.set", "use.start", "roll.start"], "says": "set, use, roll"}, {"screen": "O5", "says": "legal and it hits"}],
 "key_moments": {"SCREEN": "pnr.set"}, "camera": {"shot": "3/4, basket up", "focus": "O5"}, "mistakes": ["Leaving before the shoulder"]}
```
- **You write the offence and the coverage. You never write the path of a defender** (only an optional start spot). If the defence does not do
  what you want, change the attack or the coverage: that is the point of the tool.
- `do`: `dribble drive cut roll pop relocate move jab` (paths `[x, y, speed cap, name]`), `screen`, `use` (run off a screen), `pass`
  (`chest bounce overhead`, by `start` or by `catch`; `"lob": true` with `arc` and `speed` = high over the defence, caught in the jump, see `BALL_V2.md`),
  `handoff`, `shoot pullup layup`.
- Times are numbers or expressions on marks: `"max(help+0.95, drive.end-0.06)"`. Marks: `<id>.start .end .<name>`, `.release .catch`,
  `.set .use .shoulder .end` (screens), and what the DEFENCE does: `beat`, `help`, `help.X4`, `tag`, `contact.<screen id>`. So the kick-out
  waits for the real help. `guess` gives a value for the first iteration.
- `expect` lines are the coach's checks: `order`, `open` (metres at a time), `near`, `lane`, `screen`, `who` + `does`. A scenario only passes
  when all are true on the final positions.
- `R['notes']` / the `note` lines say when an attacker runs into a defender (he is bumped off the path, never overlapped). More than
  0.2 m means: bend the attacker's path.
- Read the strip before anything else. Then the gate (`test-play.mts`), which is stricter with the ball in the hands (catch-and-pass holds
  under about 0.35 s and overhead passes from a crowded holder fail it).

## 3. Reactive defence
50 Hz simulation. Each defender sees the attackers and the ball as they were `reaction` ago (0.16-0.20 s, up to 0.25 with `delay`;
deterministic, per player), turns role + coverage into a spot that depends on them, and runs there with human limits: start 7 m/s2
fading with speed, brake 6.5, turn 7, total 8.2 m/s2; slides 3.6, runs 4.6, sprints 6.3 m/s. He goes around bodies; the lines are walls.

| situation | behaviour |
|---|---|
| on the ball | between ball and rim, gap 0.95-1.2 m by distance; beaten = no longer in front; then he chases on the hip and, once help has the front, takes away the pull-back |
| one pass away / help side | gap or deny; ball-you-man on the help side; the strong corner stays with his shooter; nobody gives ground back while the ball is being dribbled at the defence |
| help | when the first line is beaten: the low man (or `help: "X4"`) steps forward at the ball, between ball and rim, brakes progressively, stops about 1 m in front; stunt from one pass away |
| behind the help | the next defender splits two shooters; on the pass he takes the corner, the helper runs out to the other one (X-out) |
| closeout | sprint, then brake to 1.1 m; "short" at the catch is a result, not a setting |
| ball screens | `drop` `switch` `hedge` `show` `blitz` `ice`; ball defender `over` / `under` / `ice`; he loses time only if the screen really hits him |
| back and hammer screens | the defender does not know about them until the contact |
| roller free | tag by the low man, one step late if his attention is on a shooter (`hug`, `delay`) |
| zone 2-3 | five slide with the ball (E2A Learn table + one extra spot for the ball in the gap); ball in the lane = the nearest one steps up; a cut behind his eyes is not seen |
| last guarantee | bodies are solid: centres never closer than 0.50 m to another body |

**Zones.** `scheme: "zone23"` and `"zone212"` (two up, one in the middle, two low). In `zone212` the mark `free` is the instant at which the ball comes off the screens with nobody on it, and `out: "X3"` names the one man who steps out to it
(mark `out`, `out.set`); nobody named = everybody stays at home. `pin: {"X2": 2.9}` = seconds a screened man stays behind his screen, `rim: [0.65, 1.9]` = how late the others come to the finisher and how far away they stop, `delay` counts from `free` on, so
that the reads of one play are one and the same play until the decision (`tools/tests/test_gev2_zone_offense.py`). The reel format for such a play is `kit/LECTURAS.md`.

**One play, several reads.** `"base": "base/gev2-z212.json"` in a scenario takes that file (players, start, screens, drive) and adds its own `coverage`, `actions` and `expect`; an action with the `id` of a common one changes only the fields it names.
Example: `gev2-z212-cut`, `-three`, `-inside`.

`coverage` keys: `scheme one_pass ball_screen on_ball off_screen help hug delay shade closeout reaction stunt tag` (all explained in the header of
`defense.py`). `closeout` = metres from the shooter where a man who is LATE stops (default 1.1): in `gev2-rotation` X4 ends 1.6 m away, with a hand up, and the shooter has room to land.

## 4. Screens
Kinds: `ball down back flare hammer stagger elevator handoff`. The spot is computed from the defender (0.92 m from him, 0.96 m when he cannot
see it) and from where he will want to run; `spot` fixes it by hand (second screen of a stagger, gate, hand-off). The user's curve goes round
the screener 0.66 m from his centre.

`screens.check(play)` works on any play, from tracks only. ILLEGAL when: feet still less than 0.20 s before the contact; the screener moves
more than 0.18 m/s while screening; centres closer than 0.52 m; blind screen (more than 110 degrees off his eyes) set closer than about 0.8 m;
the user runs through his own screener (under 0.5 m). Warnings: no contact; user not shoulder to hip. FIBA Art. 33 wording not live-verified.

## 5. Spacing warnings
`CROWDED` (team mates close together, screens excluded), `PAINT_FULL` (two attackers without the ball in the lane), `NO_WIDTH` (one or none
behind the arc), `BLOCKS_DRIVE` (team mate in the 2.5 m in front of the driver), `PASS_LINE_TIGHT` (the ball passes inside the reach of a
defender, with the real height of the ball). The report also gives corner occupation, clearance and speed of every pass, distance of the
nearest defender at the catch, and speed of every cutter at the catch.

## 6. Tactical intelligence (`<play>.intel.json`)
`{"play", "duration", "units", "events": [{id, type, t0, t1, players, geometry, score, text, short, how, ...}], "rejected"?}`. Sorted by t0.
`geometry` in engine metres, `score` 0..1 = how much an effect may lean on it, `how` = how it was computed. Nothing is read from the scenario:
it also works on old plays.

| type | measured as |
|---|---|
| `advantage` | the driver goes to the rim faster than 1.6 m/s and nobody is in front of him any more |
| `open_lane` | nobody closer than 1.2 m to the straight line player-rim, at every sample |
| `passing_window` | the ball (flat or over the top, 0.45 m side step) clears every defender: distance - arms at ball height - ground covered after 0.25 s. `actual` = the pass that is thrown, and `geometry.thrown` its real ball path; `closed_by` = who closes it |
| `open_shooter`, `contested_catch` | at the catch: nearest defender and seconds until anybody can contest |
| `closeout` | path, distance, how short at the catch, top speed |
| `help_commit` (`kind: tag`), `switch`, `rotation` | who leaves whom for whom, path, how far from his man; late tags say so |
| `double_team`, `mismatch`, `superiority` (`rim` / `overload`) | two on the ball; big on guard by position number; lines to the rim or men on one side against defenders |
| `screen_impact` | first contact with a set screener, point, seconds held, separation won |
| `ball_side`, `empty_corner`, `weak_side_focus` | sides and corners seen by the coach |
| `free_space` | polygon every 0.1 s: floor the attacker reaches before any defender |
| `decision` | options of the ball holder with value 0..1 and reason, and the one he takes. Opened by a catch or by a helper; the man who throws the last pass has one in any case, from the moment his defender is beaten and the window opens. A lob is valued where it is caught |
| `breakdown` | the chain of the events above, from the first advantage to the finish |

`verify(play, intel)` measures every event again at 50 Hz with simple distances; an event that contradicts the picture is removed and listed
in `rejected`. The five benchmark plays have none.
```json
{"type": "passing_window", "t0": 3.12, "t1": 3.64, "players": ["O1", "O2"], "actual": true, "closed_by": null, "score": 0.76,
 "geometry": {"from": [-2.8, 0.48], "to": [6.84, 2.73], "clearance_m": 0.21, "style": "overhead", "flight_s": 0.97, "nearest_defender_m": 4.32, "arrival_s": 1.43,
              "thrown": {"style": "chest", "clearance_m": -0.02, "closest": "X4", "after_s": 0.04, "ball_height_m": 1.51}},
 "text": "Window O1 to O2 is open, 0.2 m clear over the top; thrown as a chest pass, right at the reach of X4"}
```

## 7. The five benchmark plays

| play | teaches | key moments (s) |
|---|---|---|
| `gev2-spain` 7.4 s | the drop big is not beaten, he is screened; the shooter's man cannot leave the pop | ball screen set 1.74, contact 2.32; X1 beaten 2.84; back screen set 2.74, hits X5 3.06; lob 3.48, tag starts 3.55, catch 4.51; finish 5.13 |
| `gev2-hammer` 7.4 s | the baseline drive pulls the low man; his own man screens the last defender; skip to the corner | drive 1.11; beaten 2.00; X4 helps 2.20; screen set 3.10, contact 3.90; skip 3.66, catch 4.46; three 5.08 |
| `gev2-zone23` 8.4 s | three attackers on one side pull wing, corner and gap defenders out; the middle is empty; the last man must guard two | wing 1.64; corner 2.84; gap 3.85; cut 3.51, feed 4.33, catch 4.91; dump-off 5.41; finish 6.38 |
| `gev2-iso` 7.0 s | attack the top foot, crossover, past the hip; the low man decides the finish | crossover 2.29; beaten 3.06; X4 helps 3.26; decision 3.46; pull-up 4.38 |
| `gev2-rotation` 8.0 s | the low man helps, the next one splits, X-out; one more pass arrives before the last closeout | drive 1.24; beaten 2.14; X4 helps 2.39; kick 3.44, catch 4.14; extra pass 4.48, catch 4.88 (X4 is 3.3 m away); three 5.44 (1.9 m) |

### Quality (scripts: `scenario.py`, `scripts/test-play.mts`, `intel.py`)
Generic play gate `test-play.mts`: 82/82 checks for the five plays together. All five compile in the V3.3 engine (`gev2-bake-v33.mts`, 60 fps).

| | spain | hammer | zone23 | iso | rotation |
|---|---|---|---|---|---|
| max speed (m/s) | 4.95 | 5.41 | 4.91 | 4.24 | 5.01 |
| max acceleration (m/s2, limit 10.5 here, 22 in the gate) | 9.1 | 8.8 | 8.2 | 9.2 | 8.9 |
| `lint_play` ERROR / WARN | 0 / 1 | 0 / 2 | 0 / 1 | 0 / 0 | 0 / 0 |
| `states.py` ERROR | 0 | 0 | 3 (closeouts cut short by the next pass) | 0 | 0 |
| smallest distance between two bodies (m) | 0.52 | 0.58 | 0.57 | 0.53 | 0.52 |
| screens (feet set before contact, distance) | ball 0.58 s, 0.65 m; back 0.32 s, 0.64 m: LEGAL | hammer 0.80 s, 0.66 m: LEGAL | none | none | none |
| reaction after the stimulus (s) | tag 0.25, closeout 0.19 | help 0.20, closeout 0.19 | at rest, first step 0.21-0.27 after a pass | help 0.20 | help 0.25, X-out 0.25, closeout 0.17 |
| spacing warnings | two in the lane 4.0 | ball 0.02 m inside X4's reach at the release | dump-off 0.07 m inside X3's reach; two in the lane 5.7; O1-O4 1.9 m at 6.0-6.3 | none | none |
| advantage (intel) | 2.84 | 1.96 | overload 2.80 | 3.02 | 2.10 |
| defender at the catch / at the release of the shot (m) | 1.7 / 0.7 | 4.0 / 2.15 | 1.8 / 1.0 | - / 0.8 | 3.0 / 1.3 |
| intel events / rejected | 15 / 0 | 20 / 0 | 37 / 0 | 10 / 0 | 23 / 0 |

`tools/lab/qc/qc2.py --play ... --no-skeleton`: 0 ERROR on the five plays; alerts for a person: 13-18 short accelerations per play over its
8.0 m/s2 (8.0-9.2; defenders are capped at 8.2), 3-6 fast body turns, O2 popping backwards in `gev2-spain`, a few pass-orientation notes. Foot skate and motion look: not checked.

`tools/iq_play_validate.py` was not run: it only accepts the owner's IQ02 canonical file. Its idea (canonical facts, tolerance, PASS/FAIL) is what
`expect` does here.

### Against the older play of the same concept (same functions, old files untouched)
"Moving" = defenders who travel more than 1 m before the shot. "Still" = share of the play a defender does not move (range over the five).

| new / old | max acceleration | lint ERROR | defenders moving | still | screens | what the old play does |
|---|---|---|---|---|---|---|
| gev2-spain / spain-a-roll-ss | 9.1 / 19.0 | 0 / 1 | 5 / 2 | 24-61 % / 52-100 % | 2 LEGAL that hit / ball screen not set at the contact, back screen 1.0 m away (no contact) | X3 and X4 never move, nobody tags; roller free by 3.5 m |
| gev2-hammer / hammer-a-skip-ss | 8.8 / 19.1 | 0 / 2 | 5 / 2 | 15-59 % / 43-100 % | LEGAL / contact while the screener still moves | no help measured on the baseline drive, so the hammer has no reason |
| gev2-zone23 / zo-main (published) | 8.2 / 15.1 | 0 / 0 | 5 / 5 | 6-36 % / 45-76 % | none / 2 LEGAL, 1 not set | another idea: screens against the zone, both corners empty |
| gev2-iso / e2al9-iso | 9.2 / 17.2 | 0 / 1 | 4 / 1 | 16-80 % / 45-100 % | - | four defenders watch the drive |
| gev2-rotation / lab-lm-right-v4 | 8.9 / 13.2 | 0 / 0 | 5 / 5 | 17-44 % / 42-76 % | - | already good; one pass, no extra pass |

These numbers compare movement and legality, not video quality; the old plays were made for other scripts and the published one stays as it is.

## 8. For the coach's eye (decisions, not bugs)
1. `gev2-iso`: the pull-up is contested (X2 0.8 m on the hip). The intel values the kick to the corner X4 left higher than the shot. Which read
   should the video teach?
2. `gev2-spain`: X3 tags late and the finish is contested at 0.7 m; at that moment the weak corner is the most open man.
3. `gev2-zone23`: O2 has 2.9 m on the wing and O3 2.4 m in the corner: both could shoot. The zone spot for the ball in the gap (mid-post) is
   mine, not from the coach table. The finish is made with the last man 1 m away.
4. `gev2-hammer`: the skip leaves the hands with X4 at arm's length; right for a late read, tight as a model for young players. The ball
   goes under the backboard (highest point 2.14 m, board 2.90 m).
5. `gev2-rotation`: X3 leaves the lane to split from 2.4 s, one second before the pass. Too early?
6. FIBA wording (screens) not live-verified.

## 9. Known limits
- Only seen from above. The 3D compile runs, but nobody has judged the V3.3 or V4 bodies on these plays yet.
- Attackers do not react by themselves: the author writes the read. The defence never steals, never fouls and always knows who has the ball.
- Coverages other than drop / over and the zone, and the kinds down, flare, stagger, elevator, hand-off, are exercised by small test specs
  (human limits, legal contact, no overlaps), not by a full scenario. ICE runs, but its small spec still gives a not-set screen because X1 jumps
  into the screener: not in the tests. The gate of an elevator does not close; it is a fixed 1.1 m gate.
- Mismatch uses the position numbers, there are no body sizes. Free space, races and contests use one speed model for everybody.
- `states.py` sees a closeout that ends at more than 1.6 m/s when the ball leaves before the defender arrives (zone, X-out). The path is a normal
  deceleration; the label ends early.
- The V3.3 body turns with steps; a cutter who catches with the passer behind him can throw the ball round his body in one or two frames (the first
  version of the zone cut did: 21.8 m/s at 60 fps, now 12.7). It changes with 0.2 m of path, so measure the ball speed of the bake for every new cut.
- Catch-and-pass under about 0.35 s, or an overhead pass out of a crowd, makes the ball jump in the hands (gate: ball speed). Keep 0.4 s.

## 10. Next
1. Let a coach watch the five GIFs (`/tmp/gev2/out/tactics/*.gif`, redraw with `strip.py --gif`) and answer section 8.
2. Drive one effect per event type from the intel files and check it on the picture.
3. Full scenarios for switch (mismatch), hedge / blitz (short roll 4 v 3) and pin-down reads: curl, fade, reject.
4. Attackers who pick the read by themselves from the `decision` values, to branch one scenario into its options.

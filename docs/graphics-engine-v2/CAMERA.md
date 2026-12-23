# Cameras and quality control (Graphics Engine V2)

`template/src/gev2/cam/` turns "who matters, for how long" into a camera. Everything ends as normal `CamKey3[]` keys of
`src/t3d/camera3d.ts` (one orbit key per frame), so `World.ts` needs no change and every key can still be edited by hand.
Pure TypeScript: the same code runs in node and in the browser, no random numbers, no state between frames.

```bash
cd template
CAM="node --experimental-strip-types --no-warnings --import ../tools/lab/ball/json_hook.mjs scripts/gev2-cam.mts"
$CAM presets                                                     # names and purpose
$CAM preset gev2-spain elevated out.json '{"seconds":4,"time":[[0,1],[4,5]]}'   # one shot (a Gev2Spec)
$CAM auto gev2-spain edit.json --style signature --seconds 22     # shot list of a reel: signature | cinematic | tactical
$CAM check edit.json --json report.json                          # camera validator, exit code 1 when something FAILs
$CAM previs edit.json sheet.jpg 20 10                            # contact sheet with simple figures in a second: no render, no lock; words, pass arcs and subtitles of the edit stand in it
$CAM previs edit.json move.mp4                                   # the same as a clip of exactly the length of the piece, with its finished sound: story, timing, cameras and words before a render (20 s)
$CAM balance gev2-spain --style signature                         # where the action sits in the frame: whole play in one shot and the shots of the auto director
$CAM fill plan.json edit.json                                    # a shot list with preset names and event ids becomes an edit with cameras and effects (tools/gev2/pieces)
python3 ../tools/gev2/qc/sheet.py edit.json sheet.jpg --frames 12 --serve <bundle>   # rendered sheet of an edit with ONE short render
python3 ../tools/gev2/qc/run.py --spec edit.json --video x.mp4 --out dir             # the whole quality control (see below)
```
Baked bodies come from `$GEV2_ANIM` (default `/tmp/gev2/anim`).

## Presets
In code: `make(name, stage, params) -> {path, keys, framing}` or `preset(name, play, anim, params, intel) -> CamKey3[]`.

| preset | role | shows |
|---|---|---|
| `elevated` | tactical | main teaching view, basket up, follows who matters with a dead zone |
| `halfCourt` | wide | ten players and both corners, one still camera with a slow push |
| `aerial` | aerial | paths and spacing from above |
| `sideline` | action | court level from the side, runs with the play |
| `baseline` | action | from behind the baseline: reverse angle, mark it (`cam.allow: ["line"]`) |
| `behindAttacker` | hero | over the shoulder: his defender and the rim |
| `cover` | hero | first picture of a reel: ball handler and his man in the lower two thirds, free hall over their heads for a word on the boards (World Type `z: 1`, `at: [0, -2.78]`); 23 to 33 degrees from the side, so that the basket does not hang in the word |
| `under` | hero | from the floor beside the basket support: face, hands and net of the man who finishes; a second angle, mark it (`cam.allow: ["line", "flight"]`). For a finish above the ring: after a layup the player stands between board and lens |
| `alongPass` | hero | from behind the passer along the ball: a long pass fits into a portrait frame |
| `screenDetail` | detail | screener and the defender he hits, half a frame tall |
| `feetDetail` | detail | set feet, top foot, first step |
| `ballDetail` | detail | hands and ball |
| `intro` | intro | crane from low and far into the exact tactical frame |
| `replay` | replay | three-quarter view that walks around the key moment |

Parameters every preset takes: `seconds`, `time` (the time map of the shot, needed for slow motion), `ids`, `key` (play second of the idea),
`pitch`, `yaw`, `fov`, `goal` (wanted size), `aim` (height of the action), `safe`, `rim` / `ball` / `points` (essential for the whole shot, whatever the preset thinks: `"rim": true` keeps the basket in a tactical picture), `after` (angle of the shot before: keeps 30 degrees and the side of the line), `moves`.
In a plan, an entry of `vfx` takes `args` (every painter it makes) and `set` (`{"passArc": {...}}`: by the name of the painter). `Play.real_arc(flight)` in `tools/gev2/pieces/common.py` gives `from`, `to` and `peak` of the pass arc from the baked ball, so the drawn curve is the way the ball flies.
**Moves** stack on any preset: `moves: [{"move": "pushIn", "k": 0.08}, {"move": "handheld"}]`: `dolly`, `truck`, `rise`, `crane`, `orbit`,
`pushIn`, `pullBack`, `tracking`, `handheld` (hundredths of a degree), `whip` (transition only). All start and end with zero speed and zero
acceleration and never overshoot.

## Smart framing (`frameFor`)
For a fixed angle and lens, "this point is inside the safe area" is four planes in the space of camera positions, so the CLOSEST position that
keeps every essential point inside is a formula, not a search. It is solved for every frame over a look-ahead window; the path is an average of
those positions, and because the planes are convex the average still keeps everybody inside. The window is the dead zone: the camera does not
move for a dribble. 72 to 408 angles and lenses are compared by size, who hides whom, ball hidden, court references, bodies in the foreground,
distance to the shot before, and calm. Safe area: top 12 %, bottom 20 %, sides 5 %. When keeping everybody would make the players
too small, the least important ones are let go first (`keep`: how many always stay).

Whole play in ONE shot, 1:1 time, `$CAM check` with the bodies of 23 December 03:45 UTC, fixed tactical camera (target 0/5/1, 13.5 m, pitch 58, yaw 14, fov 42) against `elevated`:

| play | ball in the picture | whole body inside, mean of the essential players | their mean height |
|---|---|---|---|
| spain | 85 -> 100 % | 91 -> 100 % | 15.4 -> 17.1 % |
| hammer | 26 -> 100 % | 35 -> 100 % | 14.3 -> 12.1 % |
| zone23 | 56 -> 100 % | 43 -> 100 % | 14.5 -> 14.0 % |
| iso | 47 -> 100 % | 64 -> 100 % | 15.7 -> 18.4 % |
| rotation | 29 -> 100 % | 17 -> 100 % | 14.7 -> 12.3 % |

**Height of the action (`aim`).** Without a vertical target the solver put the bodies on the middle of the SAFE AREA (46 % of the frame): almost two fifths of a tactical
picture was empty wood under the lowest foot. `aim` is the height of the middle of the essential bodies (0 top .. 1 bottom): 0.52 in tactical shots, 0.50 in low ones
(`AIM` in `presets.ts`; `aim: undefined` gives the old picture). It uses only room that is free: the safe area wins, so rim, ball and subtitle line keep their place; the wish
follows the action three times slower than the framing does, and where the camera would have to hurry for it the wish is given up in steps. `check` prints both numbers for every
shot ("action at 52% of the height, 34% below the feet"). `$CAM balance --style signature,tactical`, bodies of 23 December, mean of the shots:

| share of the frame height under the lowest essential foot, before -> after | whole play in one `elevated` shot | tactical shots of the auto director | low shots |
|---|---|---|---|
| spain | 39 -> 35 % | 39 -> 34 % | 30 -> 27 % |
| hammer | 47 -> 39 % | 34 -> 29 % | 26 -> 26 % |
| zone23 | 44 -> 38 % | 42 -> 36 % | 40 -> 31 % |
| iso | 35 -> 31 % | 37 -> 33 % | - |
| rotation | 39 -> 35 % | 39 -> 34 % | 33 -> 33 % |
| middle of the action, all plays | 47 -> 52 % | 46 -> 51 % | 43 -> 47 % |

The players keep their size (16 % tactical, 23 -> 25 % low) and no shot FAILs before or after. Price: zone23 in one shot is a WARN now (camera acceleration 1.5, limit 1.4); jerk
warnings of all 55 shots 6 -> 8. A shot with a subtitle of two lines still says `safe: {b: 0.27}`: the feet then end above the text.

The validator fails the fixed camera on all five plays. After: PASS on spain, zone23 and iso, WARN on hammer, FAIL on rotation (two players 9 % tall during the
cross-court pass): such a play needs a cut, and the auto director makes one.

## Rules (`rules.ts`) and validator (`check.ts`)
FAIL: camera inside a body, the board, the floor or the stands (`place`); essential player not whole for more than 12 % of the shot (`cut-off`; WARN from 3 %); ball outside
(`ball-out`); cut while a pass is in the air or a contact is being explained (`cut-flight`, `cut-contact`); essential player far too small. WARN: `safe-area`,
`occluded`, `ball-hidden`, fewer than two of rim / three-point line / paint in tactical shots (`references`), `foreground` (somebody who does not matter close to the lens, also when only his head stands in the lower edge), `text-face` (a subtitle over a face), `text-cut` (a word of an effect
leaves the picture), `too-fast`, `jerk`, `jump-cut` (under 30 degrees and under
1.6 x size), `line` (the attack changes direction on the screen). Movement is measured in frame heights per second: that is what the eye sees.
A spec can say what a shot is for; the renderer ignores it:

```json
"cam": {"role": "tactical", "why": "the tag is late", "essential": [{"ids": ["O5", "X3"], "t0": 3.4, "t1": 4.6}], "allow": ["line"]}
```
`allow` marks an exception on purpose: `line`, `angle`, `flight`, `contact`, `speed`, `refs`, `size`; in an edit it can stand at the cut
(`"cuts": [{"after": 1, "type": "ballMatch", "allow": ["flight"]}]`). Without `essential` the validator takes whoever has the ball, his defender and the players of
the events of that moment, and wants them whole: a shot from the waist up says `"part": "upper"`. Sizes asked for (share of the frame height): tactical 15 %,
detail 45 % (WARN at nine tenths of that, FAIL at 9.5 % and 26 %).

## Auto director (`autoShots`)
`autoShots(play, intel, {anim, style, seconds})` -> `{shots, story, log}`: where are we, action, detail, payoff, replay. The key moment comes from the
events (a contact first, then who is beaten), cuts sit only where the rules allow them, time slows down softly around the key moment
(never under a third of real speed). Every shot is checked with the validator together with the shot before; when it fails, cuts badly or has
somebody large in the foreground, another preset is tried and the log says why; players too small = first the same view with fewer players. The result is a draft for a person: `"cam".beat` and `"why"` name the idea of each shot.

## Quality control in one command (`tools/gev2/qc/run.py`)
| judge | finds | source |
|---|---|---|
| bodies | planted foot slides, sole under the floor, floating, joint limits, jumps, **bodies through each other** | `motion/slide.py` + new |
| ball | physics, hands, travel, dribble, rim | `ball/validate.py` |
| tactics | impossible movement, illegal screens, spacing, events that are not true | `tactics/` + `lab/motion/lint_play.py` |
| camera | everything above | `scripts/gev2-cam.mts check` |
| graphics | more than two overlays at once, too little time to read, words outside the safe area, cut, on each other or too small, red without a defensive error, unknown marks | new |
| picture (`--video`) | black, blank, repeated frames, flashes, flicker (only where the camera stands still), clipped, crushed, ball contrast and size on a phone, red nobody asked for | new + `blink.py` |

Writes `qc.json`, `qc.md` (time, reason) and `qc.jpg` (the moments of the findings: frames of the video, or simple figures, with the players it is about
framed) and prints the table; about 3 s without video, plus 1 s per 45 frames of video. Exit code 1 = FAIL, 2 = a judge could not run.
Reads a single spec, a shot list or a piece of the editing layer (`cuts`, `layers`, closing cards with `still`; it takes the length of the
transitions and the rules of `src/gev2/edit/` when that folder is there, `GEV2_EDIT` = another place). What no shot shows cannot fail a piece: it is a WARN. **A PASS is not an approval for publishing.** Five rings under five players at the same
time are ONE graphic; give graphics that belong together the same `"beat"`. Red needs `args.why`, `args.event` (id of an event) or a defender whom an
event of that moment catches out.

## Add a preset
Write a function in `presets.ts` that calls `frameFor` with who matters (`need`), a range of `yaw`, `pitch`, `fov` and a `goal`, name it in `PRESETS` with its role, then:
`$CAM preset <play> <name> x.json`, `$CAM previs x.json x.jpg 6 6`, `$CAM check x.json`, one still. Tests: `scripts/test-gev2-cam.mts`, `tools/tests/test_gev2_qc.py`.

## Limits
- A pass across the whole court cannot be shown large in a portrait frame: the players of `gev2-hammer` and `gev2-rotation` are 9 to 14 % tall while the ball
  travels. Use `alongPass`, or cut to the receiver before the pass leaves.
- `halfCourt` in 9:16: players about 6 to 8 % tall. It is a "where are we" view, not a teaching view.
- Occlusion is measured with capsules, not with cloth and hair. Words that an edit draws on the screen (not on the floor) are checked by time and
  zone, not by reading the picture. Flicker is not measured while the camera moves.
- Bodies through each other are measured in 3D, also where the camera cannot see it: look at `qc.jpg` before you repair a hand that is hidden anyway.

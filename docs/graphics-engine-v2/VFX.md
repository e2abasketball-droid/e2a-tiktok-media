# VFX: tactical effects and the director

Status: experimental, opt-in (2026-12-23). Code: `template/src/gev2/vfx/`. Light that is drawn on the wood and in the air and explains the play at
the exact moment. Every number on screen is measured on the drawn bodies or read from `<play>.intel.json`; nothing is placed by hand.

| file | what it does |
|---|---|
| `vfx/catalogue.ts` | the 26 effects as data (purpose, moment, event, colour role, timing) and how an event becomes items |
| `vfx/painters.ts` | the effects on the floor (canvas in court metres, part of the wood: players hide them, the floor mirrors them) |
| `vfx/air.ts` | ball trail, shot arc, passing arc, column of light |
| `vfx/calm.ts` | Freeze & Explain / spot: everything that does not matter gets a third darker, same colour; skin, eyes and hair are never touched (one uniform per material, no render pass) |
| `vfx/labels.ts`, `place.ts` | short words above a player or on the floor, with a search for a quiet place |
| `vfx/director.ts`, `time.ts` | which ideas, in which order, when, how long; the time map (slow-down, stand still, ramp back) |
| `vfx/lines.ts` | V2.1: the line code, the limits, the profiles `social` and `tactical`, `lintLines()` (§1b) |
| `vfx/geom.ts`, `light.ts` | measures (steady anchor, free corridor, time to contest, pairs), one brush for all lines |
| `vfx/vfx.test.ts` | rules of the director and of the measures |

## 1. Commands (from `template/`)
```bash
R="node --experimental-strip-types --no-warnings scripts/gev2-vfx.mts"
$R direct gev2-spain clip.json --style signature          # the director's choice as a Gev2Spec (also: --lesson, --beats, --ideas, --from, --to, --no-freeze, --words 0)
$R book book.json                                         # one frame of EVERY effect; atlas <play> = the effects this play can drive
$R list                                                   # names and purposes
../tools/gev2/lock.sh node scripts/gev2-clip.mjs clip.json clip.mp4 --serve <bundle>
../tools/gev2/lock.sh node scripts/gev2-clip.mjs book.json frames/ --serve <bundle> --scale 0.5 --every 40 --range 26-959
node --experimental-strip-types --no-warnings --test src/gev2/vfx/vfx.test.ts
```
In code: `const d = direct(play, intel, {lesson: 'spain', max: 2})`, then `{...spec, ...d}`. `d.beats` (`id, clip, t, kind, players, text, detail, frozen, event, see`)
is the structure that camera, titles and voice follow; `see: {players, rim}` = who has to be in the picture, most important first.
Camera: when `cam/` is there and node runs with `--import ../tools/lab/ball/json_hook.mjs`, `direct` gives `see` to its framing solver (`frameFor`); otherwise it says so and writes a simple
camera for proofs (gev2-spain, judged by `gev2-cam.mts check`: 15.8 frame heights/s2 of acceleration against 0.7 with the solver, limit 1.4).

## 1b. The line code (V2.1, `vfx/lines.ts`)
One table says what a line means. The painters read it, `lintLines()` checks the data of a piece, `vfx.test.ts` checks that no painter invents a dash.

| line | means | looks like | rule that a machine checks |
|---|---|---|---|
| distance | how far two players are from each other now | thin rule (0.034 m) from ring to ring with a cap at each end; the figure on its middle (it slides along the rule until the body nearer to the camera does not hide it) or, under about 2.5 m, beside it | `distance`: a figure more than 0.6 m from its rule (typed `at`), or a disc measured to another defender than the figure = FAIL |
| pass | the ball goes from hands to hands | the ONLY dashed line, gold (white while it is an option), starts at the ball that is drawn, ends in the hands, thin drop line to the floor | `pass`: a dash on anything else = FAIL |
| run | what a body has already run | whole line, at most the length of a shoe (0.35 m) ahead of the hips | `future`: a whole line ahead of the body = FAIL |
| future | the way he is going to run | hollow outline, no light; it fills while he runs it | same rule |
| screen | here the body stops him | one short bar (1.1 m) at the contact, no waves | |
| shot | the way of a shot | thin whole gold arc, gone 0.25 s after the net | |

Also checked: more than two ideas at once (`amount`; one in the profile `social` = WARN), letters under 56 px (`words`), a word of the recap beside somebody who does not do it (`words`),
an overload that marks as many defenders as attackers (`numbers`), light that changes in less than half a second (`light`).

**Profiles** (`look: "social" | "tactical"` in the spec or in a shot; without it the style decides: tacticalPro, tacticalStudio, hybridBroadcast and whiteLab are tactical, the others social)

| | lines | light round a line | pool under a ring | smallest letters | ideas at once |
|---|---|---|---|---|---|
| social | x 1.12 | 0.5 | 0.75 | 64 px (21 px on a phone 360 px wide) | 1 |
| tactical | x 1 | 0.3 | 0.5 | 56 px (18.7 px) | 2 |

Rings: attack = closed ring, defence = two arcs, in front of and behind the feet (open to the left and right of the picture). They do not turn and do not pulse; the heavier the ring, the more he matters.
A help shows the threat first: `helpCommit` and `helpStep` ring the man with the ball by themselves (`ball: false` switches it off, `ball: "O2"` names him).

## 2. The effects
| effect | explains | when to use it | event | parameters | colour | draw-on / shortest life |
|---|---|---|---|---|---|---|
| `playerRing` | who matters now: ball handler, attacker, defender, helper, beaten, open | one or two players at a time; the hero of the play all the way | by hand | ids, state, r | attack | 0.4 / 0.6 s |
| `spot` | the picture calms down except one to three players | before an idea, instead of a second graphic | by hand | players, r, k | info | 0.3 / 0.6 s |
| `route` | where a body really goes, written by the body | a cut, a roll, a drive that decides the play | by hand | id, from, to, lead, tail | attack | 0 / 0.6 s |
| `ghostRoute` | what comes next: a hollow way that fills while he runs it | frozen picture, one player (frozen) | by hand | id, from, to | attack | 0.5 / 0.9 s |
| `passWindow` | a pass is on: the corridor is as wide as the measured clearance, it opens and closes with the defenders | just before the pass | `passing_window` | a, b, style, step, actual | attack | 0.36 / 0.6 s |
| `laneReveal` | nobody between a player and the rim | drive, roll, cut | `open_lane` | id, to | attack | 0.36 / 0.6 s |
| `screenImpact` | the screen hits: one short bar at the contact, as long as he is held | at the contact, never before | `screen_impact` | screener, defender, at, t, held | attack | 0.22 / 0.7 s |
| `helpCommit` | first the threat (ring under the ball), then the defender who leaves his man for it, last the man he leaves | the first step of the helper; the ball has to be in the picture | `help_commit`, `switch` | d, man, t0, t1, ball | defence | 0.36 / 0.9 s |
| `rotationChain` | who rotates, in which order | after the first help, frozen or in slow motion | `rotation` | links, steps | defence | 0.36 / 1.2 s |
| `doubleTeam` | two on the ball, and who is free behind them | trap, two at the rim | `double_team` | id, d, open | defence | 0.36 / 0.9 s |
| `mismatch` | big on small (or small on big) after a switch | post up, isolation after a switch | `mismatch` | small, big | attack | 0.36 / 0.9 s |
| `weakSide` | the side the defence has left | before a skip pass, after a help | `weak_side_focus` | sign, ids | space | 0.45 / 0.9 s |
| `emptyCorner` | nobody in the corner: room for a drive or a cut | side pick and roll, baseline drive | `empty_corner` | at, corner | space | 0.36 / 0.9 s |
| `closeoutDistance` | how many metres the defender has to run, live: a rule from ring to ring, the figure in it | at the catch | `closeout` | d, o, number | defence | 0.36 / 0.9 s |
| `chase` | one rotation the way a coach counts it: order number on the defender, the way he has run, the metres that are still missing (live) | every pass after a help, slow motion | `closeout` | d, o, from, n, size, tail, room, side, u, open | defence | 0.36 / 0.9 s |
| `spacingGrid` | distances between the five attackers | first picture of a play, frozen (frozen) | by hand | ids, numbers | space | 0.5 / 1.2 s |
| `advantagePulse` | the first defender is beaten: the wedge between him and the line to the rim | the moment he is past the hip | `advantage` | a, d | attack | 0.36 / 0.7 s |
| `openShooter` | he is open, and for how long | at the catch | `open_shooter`, `contested_catch` | id | attack | 0.36 / 0.7 s |
| `freeSpace` | floor an attacker reaches before any defender | after a help, on the weak side | `free_space` | id, frames | space | 0.45 / 0.9 s |
| `room` | how much floor he has: nobody of the defence is inside the disc, it shrinks while they arrive | after a help, at the catch | `open_shooter` | id, by; `at: [x, y]` = the floor a defender has just left instead of a man; `max` = largest radius in metres | attack | 0.6 / 0.9 s |
| `superiority` | more attackers than defenders: who is nobody's man; with equal numbers the one defender who has two men | 2 v 1 at the rim, overload of a zone, 3 v 2 behind the help | `superiority`, `weak_side_focus` | att, def | attack | 0.45 / 0.9 s |
| `ballSide` | which side the ball is on | orientation at the start, side changes | `ball_side` | sign | attack | 0.45 / 0.9 s |
| `shotArc` | the way of the shot, thin, gone with the net | finish | by hand | from, to, ghost | attack | 0 / 0.6 s |
| `ballTrail` | the eye finds the ball | every fast pass | by hand | seconds, width | attack | 0 / 0.3 s |
| `breakdownChain` | cause and consequence, step by step | replay, frozen at the finish (frozen) | `breakdown` | steps | attack | 0.36 / 2.2 s |
| `decisionTree` | what the player with the ball really has, and what he takes | frozen at the decision (frozen) | `decision` | from, options, taken, step, lock | attack | 0.36 / 2 s |

By hand, without an event: `{painter: 'playerRing', args: {ids: ['O1'], state: 'handler'}, clip: [0.2, 1.8]}` in `spec.floor`, `{fx: 'column', args: {on: 'O2'}, clip}`
in `spec.fx`, `{clip, players: ['O1', 'O5']}` in `spec.calm`, `{text: 'OPEN', on: 'O2', clip}` in `spec.labels`. Two more painters without a tactical meaning of their
own: `floorWord` and `glow`. States of `playerRing`: handler, attacker, defender, helper (looks at the ball), beaten, open (pulses), error (red, only for a
defensive error, never chosen by the director). The painters of wave 1 (`ring pulse route pass corridor zone screen label`, fx `ballTrail beacon`) still work.

**`clip` or `t0 / t1`.** `clip: [a, b]` = seconds of the clip: use it for everything that is shown while time stands still. `t0 / t1` = seconds of the play (or a
mark, `"roll.start+0.2"`): the graphic moves with the play, slow motion included.

## 3. How it is drawn
- One brush (`beam`): dark bed, soft halo, thin core, hot centre. `WEIGHT` (1.3) is the one knob for all lines: at 1.0 the thinnest did not survive 360 px.
- Halos are 26 strokes whose sum falls off smoothly (`falloff`), and the court shader takes the mean of the neighbours where they differ little (`SMOOTH` in `calm.ts`; edges of lines
  stay sharp). Five strokes with fixed alpha left steps around every line, eleven still left thin contour lines on the dark key.
- Areas (`wash`) are almost clear in the middle and bright along the edges. A flat gold area on navy looks brown.
- Light floors (`court.proj.ink`): the same calls draw paint instead of light: no bed, no hot centre, air effects with normal blending.
- Gold = attack and advantage, ice / white = defence, space, information, red = defensive error only.
- Draw-on 0.36 s with ease-out, hold, fade 0.26 s (`TIMING`). Rings follow a steady anchor: the hips, pulled toward the feet when both are planted.

## 4. Freeze & Explain, decision tree
The time map slows down for 0.16 s of play, stands still, and ramps back. During that time `calm` takes light and colour from everybody who does not
matter (V2.1: 35 % and 10 % at full strength, on white floors 24 % and 30 %, never in less than 0.5 s; ideas that follow each other hand over without the light coming back, `spread()` in `time.ts`; skin keeps everything); the players of the idea keep theirs, the floor keeps soft pools around them, and the graphics are added afterwards, so they stand out.
A decision always stands still: ring under the ball, then the two or three best real options of the event one after the other (0.42 s apart), each with a ring
filled to its measured value; after the last one the chosen option turns gold and the others step back; then the play shows it. An option thrown over the top is an arc in
the air (V2.1: from the ball that is drawn; the chosen one is the real flight; seen from a camera where it would run over the ring like a shot it flies lower until it passes 90 px beside it, `clearOfRing`; nothing on the floor but the ring he runs to). By hand: `time: freezeMap(1.6, 5.8, [{at: 3.86, hold: 2.8}])` (`vfx/time.ts`) and `clipAt(time, t)` for the clip second.
Every effect says which floor keeps its light (`light` in the catalogue: the lane, the corner, the side) and how far the rest steps back (`calm`, 0.45 while the play moves, 1 frozen).

## 5. Words
`px` = cap height on screen for a 1080 px wide frame, never under 56 (V2.1; 64 in the profile `social`). Above a player with a thin stem, or on the floor turned to the camera. The place is the
cheapest of a ring of candidates over seven moments of its life: never over a face or the ball, rather not on the shirt of somebody else (it looks like his name), inside x 56-1024, y 250-1500 of 1080 x 1920, away from other words. If no
place is free the browser prints `gev2 label "X": n overlaps ...` (look for it in the render log).
Numbers and words painted on the wood (`4.5 m`, `0.4 s`: units in lower case, figures in cells of equal width, `floorFigure` in `light.ts`; the chain) have their size in metres and grow with the distance of the camera: also never under the px of the profile, at most 1.1 m.
A painter also knows how far a floor point is from the side of the picture (`c.across(p)`, -1 to 1): the words of the chain turn inwards at the edge. The seconds of `contestClock` stand below the ring or `side`
degrees round it, clear of the ring at every size. V2.1: the figure of a distance belongs to its rule (§1b); `at` is only taken within 0.6 m of it. For other figures look for
that place with the real camera over the whole life of the figure (`Piece.place` in `tools/gev2/pieces/tactical.py`: no body in front, no foot, way or ring under it, not on the side line, inside the
picture, right limit 88 % in the lower half because of the app buttons; the worst moment counts, not only the mean).
A graphic that goes on where another one stops (the disc of `room`, then `chase` with `room: "still"`) takes over between two frames: `out: 0` on the first, `in: 0` on the second, the same
second half a frame off the grid. A fade out next to a fade in is a blink; two `calm` items that follow each other overlap by their fade (0.3 s), then the hall does not pulse.

## 6. The director's rules (all tested)
1. One idea at a time; at most `max` overlays (the idea and the ring of the man with the ball).
2. A word can be read for at least 0.9 s after it has appeared.
3. A graphic never starts before what it says is true. If the play is faster than the eye, time slows down (not under 0.4x) or stands still.
4. The same kind of idea twice is a repetition, except two screens.
5. Setup and payoff have no words: the ball writes its way, the man who gets it writes his.
6. Without a lesson it tells the general chain: what set him free, the first advantage, the decision, the finish (gev2-spain: SCREEN, BEATEN, the lob among three options).
   A lesson moves the weights (`LESSONS`: spain, screen, help, rotation, zone, iso, spacing; `auto` reads it from the play): with `spain` the second idea is BACK SCREEN.
   `beats: ['screen_impact-5', 'decision-10']` tells the story by hand.

## 7. Adding an effect
1. Painter in `painters.ts` (`registerPainter(name, (g, c, a) => ...)`): positions from `c.foot(id)`, `c.ball()`, never typed in; colours `c.pal[role]`; age in `c.since`; lines with
   `beam`, areas with `wash`, pass `c.ink`. Something in the air: `registerFx` in `air.ts`.
2. One entry in `EFFECTS` (`catalogue.ts`): purpose, moment, event types in `from`, `min`, `cast`, `build`.
3. `$R atlas <play> x.json --names <effect>`, one frame, look at it at 360 px. The test checks that every entry builds something from real events.

## 8. Measured
| what | value | command (from `template/`) |
|---|---|---|
| ring anchor to the middle of the planted feet, five finished plays | median 4.1-5.6 cm, 95 % 19-25 cm | `$R check` |
| acceleration of the ring against that of the hips (95 %) | 6.8-7.5 against 10.9-12.6 m/s2 | `$R check` |
| free corridor drawn against the clearance measured by the intelligence | 31 windows, worst 0.007 m | `vfx.test.ts` |
| seconds and metres written on the floor against the intelligence | 9 catches, worst 0.005 s, 0.006 m | `vfx.test.ts` |
| rules of section 6 | 80 cases (5 plays x 8 lessons x max 1 or 2), 30 checks per second | `vfx.test.ts` |

## 9. What the other parts need to know
- `World.ts` creates `VfxLayer` (calm and words) and updates it after the camera; `shader.ts` has a list `LATE` of hooks that run after a material's own changes.
- `calm.ts` replaces two texts in the court shader, `proj = texture2D(uProj, qp);` (smoothing) and `outgoingLight += proj.rgb`: calm goes in before it, and the light of the graphics is divided by alpha^0.8 (the canvas is
  premultiplied sRGB: decoded, a soft edge gave only alpha^2.2 of the light and took 0.7 alpha of the wood away, so halos looked dirty). If one of those lines of `Court.tsx`
  changes, `rep()` stops with an error instead of losing the effect silently.
- Several worlds can live at the same time (transitions): uniforms are written in `update`, right before the picture is drawn.

## 10. Tried and rejected
- Ring centred on the mean of the feet: a foot in the air is stored as 0, 0, 0, 0, so the ring jumped up to a metre. Now hips, pulled to the feet only when both are planted.
- Flat colour in areas and light in proportion to the decoded canvas: brown on navy, dirty halos on wood.
- Side of the floor or empty corner shown only by a light area: does not read on honey maple. Taking light from the rest does.
- Fixed camera for the sheet and `dist` by hand: ideas out of the picture. The camera now fits the points of the idea, same angle for all.
- Floor arrow and air arc for the same lob: two graphics for one pass. The floor keeps a thin dashed shadow.
- Numbers on the floor with a fixed size of 0.38 m: 43 px of cap height from 14 m, only 25 px from 23 m.
- Lines at weight 1.0: thinnest one gone at 360 px. Calm at 0.66 / 0.62: the crowd disappeared, picture felt switched off; 0.6 / 0.55 stays a gym.
- One still camera per idea with half-second moves between them: 15.8 frame heights/s2 at the swings. The solver of `cam/` follows the same list of players with 0.7.
- The lesson read from the play by default: gev2-spain told two screens and skipped the advantage. Default is now the general chain; a lesson is asked for by name (or `auto`).
- V2.1. Pass drawn on the floor with two verticals (Spain freeze): the bodies of the screen hide all of it but two dashes, nobody sees a pass (`mode: "floor"` stays for high cameras).
- V2.1. Column of light with bright sides (V2) and with sides faded over 0.42 or 0.62 of the angle: on a near camera the fall happens in 20 px and stays an edge. Now only its far half, brightest in the middle, behind the player.
- V2.1. Word of the recap placed with the bodies of the moment: it jumped from #9 to #7 and back. Now one place for its whole life, computed at fixed play seconds.
- V2.1. Rule of a distance that ends when the two are near (V2: gone under 2 m): it moves beside the two bodies instead.

## 11. Known weak points
- `breakdownChain`: words now look for their own place beside the number (`wordSpots` in `place.ts`: no number, no other word, no body in front, few lines under them, inside
  the picture; tested with four causes two metres apart in three camera directions and with a step at the edge). A step whose number itself is outside the picture stays lost: the camera has to hold it. The
  director does not choose this effect.
- Decisions from corner to corner do not fit 9:16 from half court (gev2-rotation: the four players that matter 9-11 % of the picture height, from the weak side 16-20 %). What works: stop the time, travel round to the weak side while nothing
  moves, and look back along the pass: the open man stands large in front, the rim stays in the picture (`tools/gev2/pieces/tactical.py`).
- No finished play has a `mismatch` event yet: the book shows the longest moment in which a guard has a big in front of him.
- A word keeps one place for its whole life; what cannot be avoided is only logged. The thin line to its player looks loose when the word stands far to the side.
- White floors: the chosen option, the arc and the numbers have less contrast than on wood and dark floors.
- Not measured: cost per frame of the layer, legibility with real viewers (dims, weights and speeds were judged by eye).

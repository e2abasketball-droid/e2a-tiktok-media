# E2A Graphics Engine V2 · editing layer

Titles, World Type, transitions, sports graphics, identity and export. One JSON = one finished piece. Status: experimental, opt-in; only the
separate entry `template/src/gev2/entry.tsx` knows it (composition `Gev2Edit`), `Gev2Still` and `Gev2Clip` work as before. Every frame is a pure
function of its number: no random numbers, no clock, no memory of the frame before.

The feeling: a European basketball magazine that moves. Navy, gold, a lot of air, Anton for the headline, Inter for the detail, one thin gold line,
exact timing. If a picture is clear without a graphic, there is no graphic.

## 1. Rules
| | |
|---|---|
| **One idea** | One visual idea at a time, at most two graphics on screen (subtitles, corner logo and pulse do not count). Two texts never share a part of the frame (top, middle, bottom) |
| **Colour** | navy `#0B1C3D`, gold `#C9A24D` / light gold `#EBCB83` (thin lines, small words), white `#FAFAF7` (everything that must be read). Red `#E5383B` only for a defensive error: `error: true` plus `why` with its name |
| **Type** | Anton in capitals for one to three words; Inter 600-700 for the rest. Nothing below 34 px at 1080 px width, words in the scene (labels, figures, replay) not below 56 px (11.3 px on a phone 360 px wide); subtitles 50 px, headline 176, key word 236, number 268 |
| **Boxes** | None. White text carries a soft shadow, subtitles a tight navy edge and a soft dark breath behind the letters (V2.1, for light wood); a title zone may have soft navy air behind it (no edges). No plate under subtitles, no coloured or running words, no split screen, no picture in picture |
| **Lines** | 3 px (hair) or 5 px (bold), gold. A line grows from the left and leaves to the right |
| **Grid** | margin 72, column 78, gap 12, vertical step 8 (px at 1080 width). Everything scales with the short side of the frame |
| **Time** | text arrives in 0.42 s, leaves in 0.24 s, neighbours start 0.07 s apart. It stands at least `0.45 s + 0.055 s per letter`, never less than 0.9 s |
| **Easing** | three curves: arrive `(0.16, 1, 0.3, 1)`, leave `(0.7, 0, 0.84, 0)`, travel `(0.65, 0, 0.35, 1)`. No bounce, no elastic, no spin |
| **Movement** | letters rise from behind an edge (a mask), pictures move because the camera moves. What is tied to a player follows his hips averaged over 0.36 s; its text averaged over 1.1 s, so it floats and never shakes |
| **Truth** | a figure about the play is measured in the play (baked bodies, ball track, `<play>.intel.json`). The author's own figures (`stats`, `number`) name their source |
| **Light** | at most three large brightness changes per second over the whole screen; one flash per lesson (`tools/gev2/flash.py` measures it; bright letters that travel are movement, not a change of the screen) |
| **Cut** | the hard cut is the normal cut. A transition needs a reason (table in §5), lasts 8 to 14 frames, and is used at most twice in ten seconds |

Do: let the word stand in the hall and the players run in front of it; start a graphic when the eye is free (after the cut, not on it); let subtitles
follow the voice, two lines at most. Do not: put a title over the ball or a face, name a real player, show a number nobody measured, use two different
transitions in a row because both are nice, add a sound for every line (never ball or shoe sounds).

**Safe areas** (`design.ts`, shares of the frame): `reel` 1080 x 1920 keeps text out of the top 12 %, the bottom 20 % and the right 12 % of the lower half;
`learn` 1920 x 1080 7 / 9 / 5 %; `square` 1080 x 1350 6 / 8 / 6.7 %. `PLATFORMS` lists what each app covers (working values: check them on a phone when an app
changes its buttons). `"guides": true` draws the area.

`lintEdit()` (`lint.ts`) checks what a machine can check (reading time, two at a time, zones, subtitle lines, red without a reason, flashes, too many transitions, World Type; V2.1: the line code of every shot, `line: ...`, VFX.md §1b;
`replay`: play seconds that were already seen need a `replay` layer and at most half speed, a list of cameras says why in `shot.again` and gets a warning; `release`: no transition over the moment a pass or a shot leaves the hand) and the exporter
runs it first: a FAIL stops the export. A clean list is not an approval.

## 2. One piece = one JSON
```json
{
  "format": "reel", "fps": 30, "tier": "PRODUCTION",
  "shots": [
    {"anim": "gev2/anim/gev2-spain.anim.json", "play": "{...}", "intel": "{...}", "style": "signature", "duration": 2.9, "time": [[0, 1.0], [2.9, 3.0]], "camera": ["..."],
     "fx": [{"fx": "worldType", "args": {"lines": ["Spain"], "at": [0, -1.1], "yaw": 10, "fit": 0.96, "from": 0.1}}]},
    {"anim": "gev2/anim/gev2-spain.anim.json", "play": "{...}", "intel": "{...}", "duration": 4.2, "time": [[0, 2.95], [0.85, 3.62], [3.2, 3.93], [4.2, 4.7]], "camera": ["..."]},
    {"anim": "gev2/anim/gev2-spain.anim.json", "duration": 2.3, "camera": ["..."], "still": "navy"}
  ],
  "cuts": [{"after": 0, "type": "ballMatch"}, {"after": 1, "type": "cut"}],
  "layers": [
    {"type": "subtitles", "args": {"cues": [{"t0": 0.4, "t1": 1.5, "text": "Spain pick and roll."}]}},
    {"type": "options", "t0": 3.8, "t1": 6.0, "args": {"event": {"type": "decision", "players": ["O1"]}}},
    {"type": "closing", "t0": 6.3}
  ],
  "audio": {"src": "music/cinematic/cine-03.mp3", "from": 4.03, "fadeIn": 0.05, "fadeOut": 0.9}
}
```
- `shots`: the specs of `RENDER_CORE.md` §3 with a `duration`; `intel` = `<play>.intel.json` (object or public path), needed by graphics that speak about an event;
  `still` = a picture instead of the 3D render (design work, covers) or `"navy"` = the ground of the brand (under a closing card nothing 3D is rendered).
  A path with `####` is a moving picture made elsewhere (old engine, path-traced hold), one file per frame: `"still": "gev2/seq/old-spain/####.jpg", "stillFrom": 0, "stillStep": 1,
  "stillN": 120`. Put the files in `/tmp/gev2/seq/<name>/` (or `$GEV2_SEQ`) before the bundle is built. Transitions work with it like with any shot.
  Old pictures belong to one version of a play: when its tracks, time or camera change, `showcase.py` and `before_after.py` say so and `compare.py plates <name>` draws them again.
- `cuts`: `after` = index of the shot before the cut, `type` (§5), `frames` 8-14 (each type has its own default), `args`. The two shots overlap by these frames, so the
  piece gets shorter by them. No entry = hard cut.
- `layers`: `t0`, `t1` in seconds of the piece; `args` as in §4. A layer speaks about the shot that is seen; `shot` (index) fixes another one.
- `audio`: one stem or a list (`src`, `from`, `at`, `gainDb`, `fadeIn`, `fadeOut`): files that exist already, path from the repository root or from
  `template/public`; nothing is generated here. `from` can put the drop of the music on the moment of insight.
- `px`: size factor of the whole piece with the same layout (0.5 = 540 x 960, about a quarter of the pixels for the renderer; `--scale` only shrinks the finished picture).

## 3. World Type
Words that belong to the arena (`worldType.ts`). Real Anton letters, extruded and bevelled, lit by the lamps of the shot, casting and receiving shadows, hidden by
the players in front, mirrored in the varnish; they rise out of the floor one after the other and a soft light runs over them once.

```json
"fx":    [{"fx": "worldType", "args": {"lines": ["Spain"], "at": [0, -1.1], "yaw": 10, "fit": 0.96, "look": "signature", "from": 0.1, "to": 2.8}}],
"floor": [{"painter": "worldTypeFloor", "args": {"text": "The read", "at": [0, 10.6], "fit": 0.96, "from": 0.2, "to": 3}}]
```
| arg | |
|---|---|
| `lines` / `text` | one or two short lines, capitals are made here |
| `at` | metres on the court. Behind the baseline (`y` -0.9 to -1.4) the word stands under the basket and everybody plays in front of it |
| `yaw` | same sense as the cameras: use the yaw of the shot and the word faces the viewer |
| `fit` | share of the free width the word fills at second `fitAt` of the shot (default: 0.7 s after `from`); height and centre are solved through the camera, then the letters stay where they are. The word is never higher than 2.6 m in total (`maxH` per line changes it), so it stays under the glass. Without a `yaw` the word faces the camera and `at` is only a point of its wall: seen from the side, one end reaches into the court, so check that nobody stands there (`word_behind` in `tools/gev2/pieces/signature.py` moves the wall back until everybody is 1 m in front of it). Without `fit`: `h` (cap height in m) or, on the floor, `w` / `size` |
| `look` | `signature` ivory face, gold sides · `gold` · `navy` for white halls · `light` letters of light for dark halls (the strongest one: it shines on the floor); or `colors`. `gold` needs a bright hall: in the wood hall the side away from the light turns dark bronze |
| `from`, `to`, `in`, `out`, `stagger`, `gleam`, `dim` | seconds of the SHOT; `gleam: 0` switches the running light off |
| `every`, `z` | exact seconds from letter to letter (one letter per beat); height of the word when it floats |
| `top` | with `fit`: the upper edge of the word hangs at this height (m) whatever its size. A two-digit number behind a player shows beside his head, not beside his knees |
| floor only | `outline`, `color`, `rule: false` (thin gold line under the word), `yaw` (default: reads from the camera) |

Rules: one word in the world per shot, at most eight letters in a 9:16 frame; it is the headline, so no 2D title beside it; not in front of players, never across the
basket; on the floor outside of the paint and away from the play that matters.

## 4. Layers
Times in seconds of the piece. `on` = player id, `"ball"`, `"rim"`, `[x, y]` or `[x, y, z]` in metres.

| type | example `args` | use it for |
|---|---|---|
| `hook` | `{"kicker": "Euro actions", "lines": ["Spain", "pick & roll"], "accent": 1}` | the promise, first two seconds (when no World Type says it) |
| `chapter` | `{"n": "02", "title": "The back screen", "sub": "The big is never alone"}` | where we are in the lesson. `scrim: 0.25` = less navy behind it, when a head stands there (a head in the shade looks transparent) |
| `word` | `{"text": "Late", "sub": "The tag starts from the corner", "y": 0.62}` | one word at the moment it is true |
| `shade` | `{"k": 0.85, "size": 0.34}` | navy from the top edge, behind a `word` that stands in front of lettered boards |
| `number` | `{"value": 2.7, "decimals": 1, "unit": "m", "label": "from the help to his man"}` | one measured figure, counted once |
| `subtitles` | `{"cues": [{"t0": 0.4, "t1": 1.6, "text": "The help is late,\nso the lob is open."}]}` | the voice. White only, no plate, one or two lines (`produccion/E2A_SUBTITLE_STANDARD.md`) |
| `callout` | `{"on": "O5", "text": "Free", "sub": "2.7 m from his defender"}` | names what happens to this player, with a line to him. Place found automatically where it hides least; `dx`, `dy` (shares of the frame) fix it |
| `score` | `{"home": {"name": "NAVY", "score": 71}, "away": {"name": "WHITE", "score": 70}, "period": "Q4", "clock": 18.4, "shot": 14, "ball": "home"}` | game situation. Clocks run with the PLAY: slow motion slows them |
| `shotClock` | `{"from": 8.4}` | pressure of time; the last five seconds turn gold |
| `player` | `{"id": "O1", "line": "Attacks the hip of the screener"}` | who to watch: number and role, never a name |
| `heights` | `{"items": [{"id": "O1", "text": "1.88 m", "z": 2.04}, ...]}` | who is how tall: a gold line at the top of every head, the figure above it, from the left to the right |
| `lineup`, more | `{"num": false, "stack": true, "px": 74, "y": 0.7, "scrim": false, "items": [{"id": "O2", "role": "White lab", "at": 0, "ink": "navy"}]}` | `at` = the cut to this player: the old words leave with his picture, the new ones rise in the new one. `num: false` no number on the card, `stack` one word per line, `px` size, `y` place, `scrim: false` no shade, `ink: "navy"` on a light picture |
| `speed` | `{"id": "O5"}` or `{"id": "O5", "peak": true}` | km/h, measured in the baked motion of this play |
| `distance` | `{"id": "X2", "from": 4.2, "label": "closeout"}` | metres covered since play second `from`, measured |
| `possession` | `{"label": "Seconds on the ball"}` | who holds the ball and how long, from the ball track |
| `advantage` | `{"event": "advantage"}` | five against the defenders still in the play, with the measured metres |
| `statement` | `{"lines": ["Two *screens.*", "*Three ways* to score."], "at": [0, 1.04], "size": 190, "y": 0.182, "rule": true}` | the sentence of the reel in heavy condensed type at the top, white with the `*key words*` in gold, one line after the other with the voice (`at` = seconds inside the layer). A line that is too wide gets smaller: real letter widths, never over the margin |
| `tracker` | `{"items": [{"word": "Cut", "at": 16.19, "from": 12.6}, ...]}` | how many answers there are and which one we are at: number blocks at the top, "?" until `at`, the word after it; `from` = the block that is being explained lights up. Counts as furniture (like subtitles), not as a graphic |
| `cta` | `{"lines": ["Videos like ours", "for your *club?*"], "action": "DM 'CONTENT'"}` | last card on navy with the official 2026 logo: question, what to do, logo. Without `action`: one sentence and the logo |
| `options` | `{"event": {"type": "decision", "players": ["O1"]}}` | two options with the openness the engine measured (0 to 1); the one he takes locks in gold. `pick: [i, j]` chooses others |
| `stats` | `{"title": "The hammer in numbers", "rows": [{"label": "Closeout of 10", "value": 4.7, "max": 5, "text": "4.7 m"}], "source": "Measured in this play"}` | up to four thin bars |
| `replay` | `{}` | we see it again: REPLAY in capitals of 56 px and the sign that turns back; the speed is read from the time map of the shot. Needed whenever play seconds come back (`lintEdit`: rule `replay`) |
| `lower` | `{"title": "Weak side hammer", "sub": "Drive, back screen, corner three"}` | lower third for a person, a team, a source |
| `logo` | `{"ground": true}` | reveal of the 2026 logo, 1.8 s (the PNG is uncovered, never redrawn) |
| `goldReveal` | `{}` | a gold line opens the first picture, 0.95 s |
| `pulse` | `{"on": "O5"}` | **E2A tactical pulse**, 0.46 s: one thin ring and a breath of navy. Only at the moment of insight, once per idea |
| `track` | `{"on": "O5", "seconds": 1.3}` | signature line: the path really travelled |
| `decision` | `{"event": {"type": "decision", "players": ["O1"]}}` | gold corners close around the moment, then the choice |
| `mark` | `{}` | small logo in the corner |
| `lineup` | `{"items": [{"id": "O1", "role": "Point guard", "line": "1.88 m", "at": 0}, ...]}` | one player after the other: number, position, one fact; `at` = second of the layer |
| `closing` | `{"line": "Read it. Then play it."}` | last card: navy, logo, MORE THAN A GAME. Give it 2.2 s or more and put a `"still": "navy"` shot under it. Over a dark hall: `ground: false`, with `w`, `y` (logo) and `pace`. No empty frame at the end of a reel: start the layer `cover` / `pace` seconds before the navy still and let the logo draw itself while the navy rises (`"cover": 0.9, "logoAt": -0.7`) |

## 5. Transitions
Each one is a small GLSL function over the two pictures in linear light, evaluated 10 to 28 times inside the shutter of every frame: what travels is really blurred (focusShift, freezeFlash and woodGrain do not travel).

| type | frames | reason to use it | args |
|---|---|---|---|
| `cut` | 0 | default | |
| `goldSweep` | 12 | good news: the same action, one step further | |
| `navyCurtain` | 14 | new chapter; the eye rests on navy for two frames | `logo: true` |
| `courtLine` | 13 | the action moves to another area: the three-point line opens the next picture | `at` (default the rim) |
| `ballMatch` | 14 | same ball, other angle or other play. The ball must be in the frame in both shots | `zoom` |
| `whip` | 10 | same moment, other place: the head turns to the weak side | `dir` 1 right, -1 left |
| `depthPush` | 12 | from the whole to the detail | `at`, `to` |
| `focusShift` | 14 | the thought changes, not the place | |
| `freezeFlash` | 12 | remember this picture. One per piece | |
| `jersey` | 14 | introduces one player: into the next shot through his number | `num` |
| `typeWipe` | 14 | a headline turns the page | `text`, one or two words |
| `playerMask` | 14 | the next picture is what this player sees or causes | `id` |
| `woodGrain` | 14 | time passes on the same floor | |
| `perspective` | 10 | cut on action, camera on the other side | `at`, `to`, `dir` |
| `speedRamp` | 8 | dead time: play accelerates, jumps, lands. The time maps of both shots are ramped too | `sec`, `gain` |

## 6. Export
Quick look at a cut, real frames with titles, effects and transitions: `python3 tools/gev2/edit_frames.py edit.json sheet.jpg --every 15 --serve <bundle>` (0.3 s per frame).
The whole piece as movement, without a render and without the lock: `python3 tools/gev2/edit_motion.py edit.json sketch.mp4 --step 1` (simple figures, exact cameras, time maps, cuts,
house lights, words, old plates and the finished sound; 55 s of film in about 60 s) and `... sketch.jpg --beats 126 --cols 20` (one picture per beat in 2 s). Do this first: rhythm, camera and
reading time are right or wrong here already. Materials, light, blur, arcs and floor graphics need real frames.
```bash
cd template
scripts/gev2-bundle.sh /tmp/gev2/bundle/mine
python3 ../tools/gev2/edit_block.py edit.json block.png --every 24                      # blocking sheet: 2 s, no render, no lock
node scripts/gev2-export.mjs edit.json out.mp4 --lint                                   # rules only
node scripts/gev2-export.mjs edit.json out.mp4 --preset reel --serve /tmp/gev2/bundle/mine [--segment 45] [--budget 85] [--ask 2]
python3 ../tools/gev2/flash.py out.mp4                                                  # brightness changes, PASS / FAIL
```
**Block first.** `edit_block.py` draws cameras, bodies, ball, World Type and safe area of any frame as boxes, with the same modules as the finished piece, and builds every layer
in every frame: a wrong name or a missing event is found before the machine renders for minutes.

| preset | format | video | audio |
|---|---|---|---|
| `reel` / `tiktok` / `shorts` | 1080 x 1920 | H.264 crf 17 / 18 / 16, at most 16 / 12 / 20 Mbit/s | AAC 192 / 192 / 256 kbit/s |
| `learn` | 1920 x 1080 | crf 17, 18 Mbit/s | AAC 256 |
| `square` | 1080 x 1350 | crf 17, 14 Mbit/s | AAC 192 |
| `master` | format of the piece | ProRes 422 HQ from PNG frames (.mov) | PCM 24 bit |
| `draft` | format of the piece, half size | tier DEVELOPMENT, crf 21 | AAC 160 |

Cost measured on the 4-core machine without a GPU (`PRODUCTION`, `px` 0.5): 0.8 s per frame of a shot, 2.7 s per frame inside a transition (two scenes are drawn and mixed), about
11 to 18 s for every start of the browser and 7 s when a new hall enters. A closing card over `"still": "navy"` costs almost nothing.

The exporter renders frames in segments, each under its own short hold of the render lock (`--budget` seconds at most, the rest queues again), and encodes once at the end: there is no join in the stream. The first frame of
a segment repeats the last one of the segment before; both are compared and the PSNR is written to `out.mp4.report.json` with frames, size, bit rate and loudness; below 50 dB the exporter says JOIN FAILED (exit 5).
It can be started again after a stop (frames that exist are kept). After a change of the EDIT only the frames that change can touch are rendered again (the shot, both shots of a cut, the graphics of that
moment; another word in a subtitle = the seconds around that subtitle, a shorter end = the last shot); after a new BUNDLE it refuses to mix old and new pictures: delete `out.mp4.frames`, or `--keep`. `--step 14`, then `--step 2`, then no step = the same film as a sheet, as a draft with half the
pictures and in full; every run uses the pictures of the one before. Sound: stems placed and faded, one fixed gain to -14 LUFS, true-peak limiter at -1 dBTP
(`tools/gev2/audio_finish.py`, meter of `tools/audio/e2a_sound_events.py`).
A long queue: put slots into it first and decide late. `tools/gev2/lock.sh node scripts/gev2-export.mjs --worker job.json` reads `job.json` when its turn comes; with `sets` = [[frames], [frames], ...] it renders the
first list that has missing pictures (most important first), with `until` = milliseconds it leaves at once when it is too late. Start it detached (`setsid nohup ... &`): a slot that belongs to a job with a time limit is lost with it.

**Passes for another editor.** `python3 tools/gev2/passes.py edit.json out_dir` writes the same edit three more times, with the same shots, cameras and seconds: `team` (attack in the red channel, defence in green, ball in blue),
`id` (one flat colour per player, `PLAYER_ID` in `post.ts`, ball white) and `depth` (white at the lens, black at 40 m). Export them like a film; frame n of a pass is frame n of the film. The bundle must be newer than 23 Dec, 09:36 UTC.
A pass costs less than the film: one drawing of the scene, no shadows, mirror, ambient occlusion or lens blur. Measured on 30 frames of Tactical Pro V002 at 1080 x 1920: film 1.00 s a frame, `team` 0.21, `id` 0.30, `depth` 0.17.
Good for a word behind a player, another grade for one team or blur by distance in a program that cannot run this engine. What we decided not to separate, and why:
- *Tactical graphics*: they are painted in the hall. The wood darkens under them, players cover them and the floor mirrors them; as a layer of their own they would lose all three.
- *Shadows and light* (emission): the finished picture is not a sum of layers here (lens blur, bloom and tone curve come last), so adding a shadow layer back does not give the same image. To change the light, change `light` in the edit.
- *Words*: they are a layer already (`"layers": []` exports the film without them), and after a change only the frames that show them are drawn again.
For a still that goes to a compositor use Cycles: `render.py --plate` writes the linear picture (32 bit), the depth and the player index (`CYCLES.md`).

**A film that is cut on music** is written in beats: `tools/gev2/pieces/beatfilm.py` (shots with beats and marks of the play, cameras that say WHAT must be in the picture, bars of the music in any order, one
segment in several worlds, effects from events). Example: `tools/gev2/pieces/showcase.py`.

## 7. Files and how to add something
| | |
|---|---|
| `design.ts` | all numbers of §1 |
| `timeline.ts` | shots, overlaps, speed ramps (pure) |
| `transitions.ts`, `compositor.ts` | the shaders and the canvas that mixes the two pictures. New transition = one entry `{frames, why, shutter, glsl}` with `vec3 tr(vec2 u, float p)` |
| `worldType.ts`, `fit.ts`, `anton-outlines.json` | World Type (outlines made by `tools/gev2/type_outlines.mjs`) |
| `titles.tsx`, `graphics.tsx`, `identity.tsx`, `layers.tsx` | layers. New layer = a component `({a, c})` and `registerLayer(name, component)`; `c.shot.px()` projects metres through the camera of the shot |
| `metrics.ts` | speed, distance, spells of the ball (pure) |
| `lint.ts`, `edit.test.mts` | rules and tests: `node --experimental-strip-types --test src/gev2/edit/edit.test.mts`, `python3 tools/tests/test_gev2_edit.py` |
| `template/scripts/gev2-block.mjs`, `tools/gev2/edit_block.py` | blocking sheet |
| `Gev2Scene` `onFrame` | the one hook in the render core: hands the finished canvas to the compositor in the same moment it is drawn |

Proof sheets: `python3 tools/gev2/edit_sheets.py plates`, then `layers | transitions | world | formats` (renders through the lock); `spec demo` and `spec cuts` print the demo edit and
the reel of all transitions. A sheet is one long edit of which only the needed frames are rendered (`gev2-export.mjs --worker` with `pick`), so the page, the fonts and the athletes
load once: use the same way for covers and for checking single moments of an edit.
Pictures: `edit/demo.jpg` (demo edit), `edit/world_type.jpg` (the looks of World Type), `edit/layers.jpg` (every title and graphic), `edit/transitions.jpg` (three frames of every transition), `edit/format_16x9.jpg` and `edit/format_4x5.jpg` (the texts in their safe areas).

# HOW TO DEFEND A 2-1-2 ZONE · V1 · QA

Master `e2a-how-to-defend-212-zone-v1-master.mp4`: 62.65 s, 1080×1920, 30 fps, −14.6 LUFS, −1.6 dBTP (measured
ebur128 on the exported file). Not published. Tools actually used: Remotion + three.js (Tactical3DV2, Motion Engine V4),
Python, ffmpeg, ElevenLabs (narration + Scribe). No Blender, nothing purchased.

## 1. Defensive movement + coverage audit
`validation/zone212def-validation.md`: **70 PASS / 0 FAIL** on the engine frame dump (120 fps).
Formation (frame 0 reads 2-1-2, nobody moves during the set), X2 first displacement 4.15 s vs O1_PASS_RELEASE 4.00 s,
every movement onset ≥ 0.15 s after a ball event and inside a moving state, coverage per ball position (wing, corner,
cutter, flash, top, closeout, box-out, rebound), the four calls backed by real actions, speeds ≤ 5.6 m/s (defence),
|accel| ≤ 9.5 m/s², min spacing ≥ 0.55 m, no ball jump > 0.2 m/frame.

## 2. Timestamped animation review (video time)
| t (s) | What happens | Check |
|---|---|---|
| 0.0 | Set 2-1-2 + title; O1 dribbles at the top (0.52× slow) | first frame = formation + title, no logo |
| 3.2–6.4 | TWO UP / ONE IN THE MIDDLE / TWO DOWN LOW lit with the words | rings on the right defenders |
| 8.1 | O1_PASS_RELEASE on "move"; X2 tagged HOLDS until then | no defender moves before the release |
| 8.1–9.8 | five routes draw while the ball flies; catch on "air" | MOVE ON THE PASS / ARRIVE ON THE CATCH |
| 11–17.5 | X2 contains (CONTAINS), rotation chain links the four behind | X1 middle lane, X3 shade, X5 corner-ready, X4 rim |
| 17.9–25 | corner pass; X5 controlled closeout, X3 in front of the post (O5 baseline cut), X4 RIM | X3 not a second trapper |
| 25.2–30.3 | ball out, O3 flashes, X3 DENIES, lane crossed out, NO PASS | no fake steal |
| 30.3–36.2 | DANGER ZONES (wings & corners lit), reversal, skip, X1 UNDER CONTROL | X1 stopped (< 0.6 m/s) at the release |
| 36.2–40.3 | replay of X5's corner closeout, low camera: SHORT STEPS / HAND UP / PROTECT THE BASELINE | baseline wedge |
| 40.3–45.0 | TALK: BALL! (X2, 41.9), HELP! (X5, 42.3), CUTTER! (X4, 43.4) each replayed when true | |
| 45.0–50.7 | SHOT! contest, FIND A BODY / BOX OUT (four box-out links), X4 secures the rebound (≈49.0) | ball caught above the shoulders, never touches the floor |
| 50.7–56.8 | the four rules, each on its own replay | |
| 56.8–62.65 | FIVE DEFENDERS. ONE CONNECTED UNIT. (zone hull + links), logo from 59.7 | |

Fixed during review (pass 1 → 2/3): recap titles clipped on two lines → one line; recap / close / talk cameras too
far → closer per-moment cameras; HELP! pin was at the frame edge → camera re-aimed (shot re-rendered and spliced).

## 3. Editorial review
Hook in the first frame (formation + title), one idea per line, every graphic tied to a word of the narration.
Rhythm: no shot longer than 7.7 s; replays only where the brief asks for them (closeout, calls, recap).

## 4. Audio review
One new Nathaniel take (eleven_v4, 1 generation, no voice settings, direction tags), lines placed with silences for the
picture, no time-stretch. Music: E2A's own cinematic bed cine-09 (extended with a bar-aligned repeat), ducked under
the voice; no ball-bounce or cartoon sounds. Integrated −14.6 LUFS (target −14 ±1), TP −1.6 dBTP.

## 5. Silent-viewer test (sound off, subtitles + graphics)
1 What zone? 2-1-2 (title + rings) ✓ · 2 When does the defense move? on the pass ✓ · 3 Who guards the wing ball? the
top defender on that side ✓ · 4 Who takes the corner? the low defender ✓ · 5 Who fronts the post? the middle ✓ ·
6 Who owns the high post? the middle (DENIES, NO PASS) ✓ · 7 Danger zones? wings & corners ✓ · 8 How to close out?
short steps, hand up, baseline ✓ · 9 What do you call? ball / help / cutter ✓ · 10 What after the shot? body, box out,
rebound ✓.

## 6. Smartphone test
Checked on 360×640 downscales: titles and pins readable, subtitles at y 1500 do not cover the action.

## 7. Coach review (known limits, honest)
* The rebounder catches the ball standing (arms up, no jump): the engine has no rebound jump yet.
* The opening dribble runs at 0.52× (the set is 4 s of engine time stretched under 6.7 s of narration).
* The wing section holds the wing shape at ~0.13× while the line is explained (players nearly still, camera moving).
* Fronting the low post is a coaching choice (some coaches play behind); the brief's version is shown.
* Area box-out is taught as "find a body in your area"; the free defender goes to the ball.

## 8. Final verification
Master exported and inspected (contact sheets, frame grabs at every call), audit PASS, loudness in range,
diagnostics A–G rendered from the same simulation, nothing published or scheduled.

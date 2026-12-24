# V3 · Finishes: test log

Question: what makes a layup, a catch in the air and the seconds after a release look like a body with mass?
Plays: the three reads of the reel `e2a-zone-offense-remaster` (`gev2-z212-cut`, `-inside`, `-three`). Read in the joints of the final bodies (`fin.py`, `air.py`, `lay.py` of the night: numbers per
frame) and in stills. Nobody has watched them in motion yet.

## What was wrong in V2.1 (and in the reel V001)

- A layup had no momentum. The run ended under the basket, so the engine braked him while he was in the air: O3 (cut) 1.3 to 0.0 m/s and 12 cm of way in 0.6 s of flight; O5 (inside) 0.9 to 0.0 m/s.
  Nobody can brake in the air: it reads as a jump on a spring.
- The shooting arm stayed 51 cm over the shoulder for 0.55 s after the release, through the landing, then fell 83 cm in 0.2 s. The jump shot of O1 did the same.
- EVERY layup of the engine (V3.3 body, so also the reels already published) has a hitch in the air: 0.2 s after the release the hips drop 7 cm in one frame. That is 11 to 13 g; gravity is 1.
  Found with the new check `python3 tools/gev2/motion/flight.py file.anim.json`, which reads the vertical acceleration of the hips while no foot is on the floor.
- O5 (inside) landed from the lob at 11.03 s and left the floor again at 11.12 s: 0.09 s of contact. Impossible.

## Layup in stride (`"rise"` in tactics/scenario.py)

Speed over the floor, way in the air, lowest hips after the landing (a man of this size stands at about 100 cm), distance from the falling ball to his body.

| # | speed · at · out · bend | In the air | Landing | Ball to body | Kept |
|---|---|---|---|---|---|
| F1 | V2.1 (no rise) | 1.3 to 0.0 m/s, 12 cm | 87 cm, he just stands there | 59 cm | no |
| F2 | 2.2 · 0.80 · 0.55 · 8 (start out+0.48) | constant, 1.4 m | 82 cm | 6 cm: falls on his arm | no |
| F3 | 2.0 · 0.70 · 0.50 · 8 | constant | 67 cm, 0.23 s under 80 | 2 cm | no |
| F4 | 2.2 · 0.80 · 0.55 · 8, start out+0.46, landing short (F9) | constant | 86 cm | 0 cm: touches him | no |
| F5 | same · out 1.0 · bend 14 | constant | 83 cm, runs out | 38 cm | no: the lint finds a spike in the turn |
| F6 | same · out 1.0 · bend 0 | constant | 71 cm, 0.22 s under 80, 116° in the knee | 41 cm | no: a lunge |
| F7 | out 0.8 · bend 6 / out 0.7 · bend 9 | constant | 69 and 75 cm: he brakes with a long step | 26 and 19 cm | no |
| F8 | 2.1 · 0.75 · 0.9 · 8 | constant | 72 cm | 23 cm | no |
| F10 | 2.2 · 0.80 · 1.0 · 9 | constant | 80.5 cm | 39 cm | no (F11 a little better) |
| F11 | 2.2 · 0.80 · 1.0 · 11 | 2.4 to 2.5 m/s, 1.38 m, rise 43 cm (gravity 44) | 81 cm, never under 80 | 38 cm | no: he stops in the middle of the lane and #21 hides him from the camera of the reel |
| F12 | 2.2 · 0.80 · 0.9 · 12 | constant | 80 cm, 0.03 s under | 30 cm | no |
| F21 | 2.2 · 0.80 · 1.4 · 10, and 18° more in each third of the way out (`curve`) | constant, 1.39 m, rise 44 cm | 80 cm, still 2.7 m/s after 0.3 s: he runs out in an arc and stays visible | 57 cm | **yes, the defaults of `rise`** |
| F22 | out 1.2 · curve 14 / out 1.5 · bend 11 · curve 10 | constant | 80 and 79 cm | 47 and 58 cm | no (F21 a little better) |

## The rest of the finish

| # | Test | Result | Kept |
|---|---|---|---|
| F9 | `GEV2_STRIDE=5`: after a layup in stride the V3.3 landing stays 5 frames instead of 14 (compile.py) | The captured run takes over as soon as he is down. With 14 frames both feet stay pinned while the body goes on: hips 47 cm | yes (0 = as before) |
| F13 | `GEV2_SETTLE=1`: after a layup the fingers follow the ball for 0.1 s, the arm comes down with the body, is at chest height when he lands, the other arm opens for balance (behave.py) | Wrist +51 cm at the release, +15 at the landing, 0 at +0.07 s, no drop | yes (0 = V2.1) |
| F14 | The same idea for the jump shot: the arm starts down 0.1 s sooner and takes 0.63 s instead of 0.37 (shotform.py) | 70 cm in 0.6 s instead of in 0.2 s | yes (0 = V2.1) |
| F15 | Inside read: roll starts at out+0.34 (catch 10.65 s) | He hangs before the lob: 0.68 s in the air | no |
| F16 | out+0.38 (catch 10.67) | Still 0.6 s in the air | no |
| F17 | out+0.40, the screener leaves at free+0.52, layup at catch+0.65 | Catch in the air 0.43 s (rise 26 cm, gravity 23), 0.19 s on the floor, second jump 0.57 s | **yes** |
| F19 | `GEV2_FALL=1` (motion/flight.py): after the release the hips fall on ONE parabola to the first touch of the shoe; what is left of the speed runs out in the knees during 9 frames | Pull in the air: cut 13.1 to 1.1 g, inside 10.8 to 1.1, spain 11.5 to 1.1, zone23 10.6 to 1.1. Lands at the same moment | yes (0 = V3.3) |
| F20 | The same, but down to the moment his weight is on the foot (5 frames later), 13 frames in the knees | He sits down on one leg: hips 74 cm | no |
| F18 | Roll before the end of the screen | The judge calls a moving screen: ILLEGAL | no |

Also mended on the way: `motion/plant.py` stopped the bake of a whole play when the foot that pushed off never came back to the floor before the end of the file (now a test).

Seen in stills (`f4p.jpg`, `f1p.jpg` of the night, V001 over V3 at the same film frames): V001 is a man who hops on the spot with his back to the camera; V3 is a layup off one foot with the other knee up, a
landing that gives in the knees and three steps out.

The two V3 plays live beside the ones of V001, which stay as they were: `tools/gev2/tactics/scenarios/v3/` and `template/tactical/plays/v3/`. A finished edit takes them with
`tools/gev2/pieces/upgrade.py edit.json new.json --plays template/tactical/plays/v3`. Releases and makes stay at the same second (11.36 and 11.76 s), so voice, captions and sound stay in sync.

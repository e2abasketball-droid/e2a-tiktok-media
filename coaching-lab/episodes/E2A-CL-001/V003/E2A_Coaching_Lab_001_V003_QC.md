# Quality control · Coaching Lab 001 V003

**What was really inspected.** Claude looked at still frames: the whole draft in contact strips (every 4th to 6th frame), the transition every 3rd frame, the last frames of the master shot by shot, and full-size details of the coach, the lay-ups and the correction. Claude **cannot watch the film at normal speed and cannot hear it**. The audio was measured and transcribed. A person still has to watch and listen to it once.

## Passes
| Pass | Result | How |
|---|---|---|
| A. Coaching and mechanics | OK, coach review pending | 27 of 27 drill rules on the plays (`tools/cl001v3_validate.py`): start places, commitment before the pass, who recovers, who runs back, the coach never in the way |
| B. Transition | OK | the same bodies and the same frozen second on both sides; no jump of size or place in the strips; one change from dark to bright at 5.0 s |
| C. Environment | OK | own hall, no crowd, no boards; the walls stay in the same place when the attack changes baskets |
| D. Uniforms | OK | grey against gold is readable from above, at player level and at phone size |
| E. Animation | OK with the points below | strips and automatic judges |
| F. Graphics | OK | never more than two at a time; red only for the mistake; compact panels in practice |
| G. Voice and sound | measured OK, human listening pending | one take; raw take 148 of 148 words exact; no ball bounce |
| H. Technical | PASS | table below |
| I. Phone | OK on small stills | the two players of the read fill the picture in the mistake and in the correction |

## Measurements on the master
| Check | Value |
|---|---|
| Format | H.264, 1080×1920, 30 fps, 1,482 frames, 49.4 s, 14.5 Mbps, 92 MB; audio AAC 48 kHz |
| Loudness | −14.0 LUFS, true peak −2.1 dBTP; music 16.5 dB under the voice |
| Audio gate (`tools/audio/e2a_audio_gate.py --master`) | PASS; last word ends at 47.4 s, nothing cut |
| Speech-to-text of the last 10 s | complete and word for word up to "next practice" (55 credits; done on the first master, the sound of these 10 s is the same in the final one) |
| Large brightness changes | at most 1 in a second (limit 3): PASS |
| Flicker between neighbouring frames | only at the cuts |
| Type check and editing tests of the engine | clean; 18 of 18 |
| Automatic judges of the picture (`tools/gev2/qc/run.py --final`) | flash and sound PASS, bodies without faults; **ball, tactics, basketball, camera, graphics and picture still report faults**. Every kind was looked at; the ones left are declared below |

## Corrections made after looking at the pictures
| Seconds | Problem | Fix |
|---|---|---|
| 4.9 | the gold edge of the transition painted a yellow pillar on the wall | the edge now lives on the floor |
| 4.95–7.0 | the drill title stood 1.65 s | 2.0 s, and the cut waits until the coach has caught the ball |
| 7.0–9.3 | the third lane left the picture | wider camera |
| 9.3–12.8 | one picture for 3.5 s | cut to the view of the rim defender at 11.1 |
| 22.5–24.0, 30.4–33.4 | **first master: mistake and correction were too far away**, smaller than in V002 | both now close on #1 and #4, from exactly the same place; the camera follows only the good pass |
| 25.2–28.5 | the reason was seen from high above, without the coach | lower camera; the coach comes in with his arm up |
| 28.5–30.4 | the coach pointed at an empty floor | he corrects standing among the players |
| 33.5 | a forearm crossed a head for 0.08 s | the cut starts later |
| 41.2–42.8 | the next three walked through the running attack | they step on after the ball has passed |
| 21.5, 32.5 | three graphics at once | the pass trail was removed |

## Left on purpose, declared
- The ball is out of the picture when the subject is a person: the two defenders (9.3–12.8), the coach (24.1, 45.8), the sprint back (39.2), the next group (41.2).
- `WIDE WINGS` stands 0.9 s: it follows the voice.
- Whole-court pictures at 7.0–9.3 and 35.9–39.1 show small players, because the subject there is who stands and runs where.
- At 15.6 a wing runs past the coach at half a metre. They do not touch.
- The judges call a travel when the coach walks with the ball before the rep (8.2, 9.3), and see #1 move his pivot foot 28 cm after the catch (13.5). A strict referee could whistle the second one; it lasts two frames.
- "Out of bounds" warnings in the second half: the judge only knows one half court.
- One pass leaves the hands a little faster than gravity allows (22.3), and #3 starts one movement abruptly (34.1). Neither is visible in the frames.
- "Flicker" at 0.3: it is the lit advertising text that moves past in the arena.
- "Camera in the stands" at 28.9: the camera stands beyond the side line, where this hall has no stands.
- In the shot at 30.4 the play runs at 84 % so that the pass falls on "THEN".

## Success table (honest marks by Claude, from frames and measurements)
| | V002 | V003 | Why not higher |
|---|---|---|---|
| Value for a coach | 9 | 9 | one mistake is taught well; the guide is needed for the rotation of the wings; no coach has reviewed it |
| Editing | 9 | 8.5 | calmer than V002: 22 pictures against 30 |
| Realism of the environment | 7 | 8 | believable and clean, but it is still a 3D drawing: flat even light, plain walls, nobody else in the hall |
| Transition | 6 | 9 | the most original part of the film; the wall changes in only four frames |
| Identity | 9 | 9 | clear series signature; the logo itself is small |
| Animation | 8 | 8 | same body system as V002; the coach is expressive with his arms, but his face and hands are simple and he walks like a player |
| Graphics | 8.5 | 9 | small panels are cleaner; the text is still 2–4 words, the guide holds the rest |
| Method (mistake, reason, correction, rep) | 8.5 | 9.5 | the error is said by the voice and shown, but the players do not answer the coach |
| Voice | 9 | 9 | exact words, natural pauses; not heard by Claude |
| Readable on a phone | 8 | 8.5 | two whole-court pictures with small players |
| Reusable | 8 | 9.5 | two worlds, transition, coach and panels are settings |

These are opinions, not measurements.

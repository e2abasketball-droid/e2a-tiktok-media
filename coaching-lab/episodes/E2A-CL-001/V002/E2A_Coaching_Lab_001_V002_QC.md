# Quality control · Coaching Lab 001 V002

**What was really inspected.** Claude looked at still frames: the whole draft at every second frame in contact strips, then the final frames in strips (every 3rd to 8th frame) and consecutive frames at full size where the ball changes hands, at the lay-ups and at the stops. Claude **cannot watch the film at normal speed and cannot hear it**. The audio was measured and transcribed. A person still has to watch and listen.

## Passes
| Pass | Result | How |
|---|---|---|
| A. Script and coaching | OK, coach review pending | every sentence says what the coach does; the drill rules pass 27 of 27 (`tools/cl001v2_validate.py`) |
| B. Animation and camera | OK with the declared points below | strips, consecutive frames, engine judges |
| C. Graphics | OK | words sharp, red only for the mistake, graphics lie on the floor and players walk over them |
| D. Retention | OK by numbers | 30 pictures in 49.8 s, 1.7 s on average; basketball in frame 0; logo only on the floor until the final card |
| E. Audio | gate PASS, human listening pending | one voice take, no ball bounce, library music and effects |
| F. Technical | PASS | table below |

## Measurements on the master
| Check | Value |
|---|---|
| Format | H.264, 1080×1920, 30 fps, 1,494 frames, 49.8 s, 13.7 Mbps, 86 MB; audio AAC 48 kHz |
| Loudness | −14.0 LUFS, true peak −2.1 dBTP |
| Audio gate (`tools/audio/e2a_audio_gate.py --master`) | PASS; last word ends at 49.0 s, nothing cut |
| Large brightness changes | at most 2 in a second (limit 3): PASS |
| Joins between render blocks | identical |
| Speech-to-text of the last 10 s of the master | word for word the script, complete up to "next practice" (55 credits) |
| Picture judge | 2 remarks: at 10.9 s one frame between two titles is 5 levels darker (it falls on the cut); at 32.1 s 1.13 % of the pixels change while the camera moves behind #4 (limit 1 %). Both looked at, not visible as flicker in the frames |

## Found and fixed
| Time | Problem | Fix |
|---|---|---|
| 1.6 | the ball floated to the hands for five frames | the cut skips the gather |
| 15.2, 30.7 | the lay-up touched the ring | new finish, off the glass |
| 19.0 and at every title change | brightness jumped between two titles | the shade holds |
| 2.2, 8.9, 34.0 | words over players were blurred | drawn on the finished picture |
| 4.4–5.6 | full-court view stood still with tiny players | the camera comes down to the half-court line and the three starters are marked |
| 31.4–35.8 | the ring under #4 was missing and the attack routes stopped at half court | the graphics layer now reaches the whole court; solid arrows |
| 32.7–33.7 | one second of tiny players | the picture starts close and pulls back |

## Left on purpose, declared
The automatic judges still mark these. They were looked at and accepted.
- The ball is outside the picture at 8.3–10.9 (the two defenders), 35.9–38.0 (the sprint back) and part of 41.7–44.1 (next group): the subject is the player.
- The cut at 23.3 falls while the pass is in the air: it shows the consequence.
- Title, ring and word over a player count as three graphics at 2.2, 9.3 and 33.8; they say one thing.
- Fast camera moves at 5.3, 32.9, 40.6 and 42.7.
- "Out of bounds" warnings in the 2 v 1: the judge only knows one half court.
- One defender of the early pass stands 20 cm from another player at 37.8, outside the picture.
- Wide pictures at 15.6–17.3 and 19.7–20.7 show small players, because the subject there is the distance between them.

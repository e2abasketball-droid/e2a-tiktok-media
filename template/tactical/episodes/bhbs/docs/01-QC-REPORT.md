# BOX HANDOFF INTO BACK SCREEN: QC report (12 Dec 2026)

One simulation (`tactical/plays/bhbs.json`, generator `tactical/specs/_gen-bhbs.py`) drives the three camera renders and the reel.
Reference: owner's clean broadcast clip, La Laguna Tenerife (yellow, offence) vs Galatasaray (private; never in this repo).
A side-by-side contact sheet (real vs 3D broadcast camera, 7 moments) is delivered privately with the videos.

## Automatic gates
| Gate | Result |
|---|---|
| `scripts/test-play.mts bhbs` | 30/30 PASS |
| `tools/bsts_validate.py` (box set rules, screens, handoff, back screen, lob) | 71/72: X4 is 2.9 m from O4 at the wing catch (limit 2.4). Accepted: X4 is still recovering from the baseline screen, as in the real clip. |
| `tools/e2a_ball_control.py` (possession, pass orientation, stationary holder) | 10/10 PASS |
| `qc-realism-v33` (10 players) | foot slide max 0.6-1.0 cm, 0 over 2 cm; floor penetration 0; minor: O5 elbow 155-165 deg at the dunk reach, 2 short ball-arm touches (0.06 / 0.03 m) at the gather and after release, small head/pelvis pops on X2/X4/X5 after the score |
| Dunk probe (`scripts/bhbs-dunk-probe.mts`) | release 3.22 m, ball crosses the ring plane 0.003 m from centre (limit 0.105): PASS, net reacts on the make |
| Audio (`e2a_audio_gate`) | -14.4 LUFS, TP -1.2 dBTP, LRA 4.5; G3 "effects over speech" N/A (no narration, caption timings only); human listening PENDING |

## 14-point comparison with the reference
| # | Point | Result |
|---|---|---|
| 1 | Starting spots (box: O2/O4 low, O3/O5 elbows, O1 top right) | OK |
| 2 | Screen order (O2 for O4 baseline + O5 for O3 at the elbows, simultaneous) | OK (set 0.80 s / 1.22 s) |
| 3 | Routes (O4 baseline to right wing, O3 to left wing) | OK |
| 4 | Defensive reactions (fight-through, show, help, late X5) | OK |
| 5 | First pass O1 -> O4 | OK: catch 2.92 s (real ~2.9 s) |
| 6 | Handoff O4 -> O1, no teleport | OK: stationary holder, exchange 3.93-4.09 s (real ~3.6 s) |
| 7 | Back screen timing (set before O5 uses it) | OK: set 5.74 s, O5 cuts 6.09 s |
| 8 | O5 pivot cut to the rim, right side of the paint | OK |
| 9 | Final pass trajectory (high lob, not alley-oop) | OK: lob 6.96 s, catch on the floor 7.58 s |
| 10 | Catch, gather, two steps, one-hand dunk | OK: take-off 7.92 s, release 8.29 s, make 8.43 s |
| 11 | Foot contacts | OK (see qc-realism) |
| 12 | Proportions | OK (v33 athletes) |
| 13 | Glitches / clipping | minor arm-ball touches listed above |
| 14 | Animation continuity | OK, no frozen frames in the 3D |

Known difference: the 3D runs about 0.8 s slower than the real play to the dunk (8.4 s vs 7.6 s). The gap builds up between the handoff and the back screen,
where the engine needs extra time for a clean screen set and a legal cut. The brief's 7 s target is not met; realism was prioritised.

## Reel
1080x1920, 30 fps, ~29.7 s (brief 18-24 s; longer because of the real-footage window the owner added). 3D hook -> full play (tactical, 1.0x)
-> REAL PLAY (6.4 s, Tenerife vs Galatasaray; the player-UI play icon in the recording, 1.55-2.45 s, is skipped with a 0.2 s dissolve)
-> breakdown BOX FORMATION / OFF-BALL SCREENS / HANDOFF / BACK SCREEN / OPEN DUNK -> FOLLOW FOR MORE BASKETBALL IQ + 2026 logo.
White minimal subtitles carry the explanation (no narration was requested; no ElevenLabs credits spent).

## Rights
The real segment is broadcast footage (Basketball Champions League). Instagram/TikTok may claim or mute it. Not published.

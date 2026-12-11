# QC report, E2A_Box_Screen_The_Screener_V2_9x16_master.mp4 (11 Dec 2026)

Only checks that were actually run are listed. Claude cannot hear audio: every audio statement is signal analysis or STT.

| Check | Result |
|---|---|
| Format | 1080x1920, 30 fps, 30.7 s, H.264 + AAC 256k; raw GitHub copy sha256 = local (08b63e9e...) |
| Handoff gate (tools/bsts_v2_gates.py) | PASS: catch 3.49 m/s, reach 0.94 m, no ball teleport, rip 0.16 s, 2 exit floor contacts, peak 4.8 m/s, stop, legal jab, no re-dribble |
| qc-handoff.mts | PASS (fingertip 0.112 m) |
| X1 gate | PASS: rim side always, max sep 2.50 m (during the screen), recovered 0.52 s, stabilised 0.99-1.10 m, no idle > 0.5 s |
| Defence gate | X1-X5 never frozen >= 0.8 s |
| Tactical validator tools/bsts_validate.py | 72/72 (lob over the defence 2.82 m, X1 pressure 1.52 m, X5 attention 109 deg) |
| scripts/test-play.mts | 30/30 |
| Total gates | 23/23 PASS |
| Realism v33 | no foot slides > 2 cm; small arm-ball contacts remain (O1 forearm 1.5-1.7 cm, O1 upper arm 8.3 cm at play 3.83 s, O4 forearm 2.5 cm, O5 head 6.9 cm as the lob arrives) |
| Technical previews TEST01-05 | rendered without graphics (tactical + lateral + half-speed repeat), reviewed as contact sheets |
| Labels | SCREENER / GETS THE SCREEN / CUTTER / FINISHER pinned on O5 (pinV2 placement), one at a time; checked on stills |
| Black frames | 0 |
| Floor flicker | 0 bad frames of 921 |
| Loudness | -14.1 LUFS integrated, LRA 2.1 LU, peak -2.2 dBFS (limiter -2.2 dB) |
| First 5 s / last 10 s | -13.0 / -14.5 LUFS, peak -2.2 dBFS; voice starts at 0.18 s |
| Audio gate | OVERALL PASS, 8 events, 1 riser, 2 clicks, no banned sounds (no bounce, no squeak) |
| Master audio = mix | narration validator render stage PASS (lag 0 ms, SNR 34.9 dB) |
| Script integrity (real STT of the take) | 85/85 words, PASS |
| Final 10 s STT (Scribe on the master) | "Before the help arrives, the player who started by setting screens finishes the play. That's how you screen the screener." = approved close, no restart |
| Beginner no-sound test | titles + subtitles + O5 labels carry the story on the 1 fps contact sheet (qc/contact_sheet.jpg); this is Claude's reading of stills, not a test with a person |
| Hook previews A/B/C | 3.3 / 3.68 / 3.3 s, -14.0 LUFS each; each line cut before the next hook's first word |
| Human listening | PENDING (owner) |

Known limits (honest): the back screen and the cut are shown at 0.36-0.39x because the voice explains them more slowly than
they happen; the finish is a layup (no dunk in the engine); the hook shots are overhead, players are medium-small on a phone.

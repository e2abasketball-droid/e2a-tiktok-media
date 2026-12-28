# 02 Timeline V2: HOW THE 2-1-2 ZONE ROTATES (master, hook A)

Same ten passes, same defenders and rotations as V1 (spec `tactical/specs/_gen-zone212rot.py --id zone212rot2`); only the pass
times move to fit the V2 narration. One continuous shot, one camera, real time, 30 fps, 21.08 s.
Frame numbers (f) are video frames at 30 fps (video time = play time).

| event | pass | source release (s) | V1 release (s) | V2 release | V2 catch | active | support | narration over it |
|---|---|---|---|---|---|---|---|---|
| E01 | O1 > O2 | 0.62 | 0.46 | 0.85 s (f26) | 1.40 s (f42) | X1 | X2, X5 | Watch the whole zone |
| E02 | O2 > O4 | 1.52 | 1.56 | 3.33 s (f100) | 3.88 s (f116) | X5 | X2, X3 | Into the corner, the low defender |
| E03 | O4 > O2 | 2.43 | 2.67 | 6.16 s (f185) | 6.71 s (f201) | X1 | X2, X3, X5 | Ball back out, everyone |
| E04 | O2 > O1 | 3.33 | 3.77 | 7.21 s (f216) | 7.75 s (f233) | X2 | X1, X3 | everyone recovers. |
| E05 | O1 > O3 | 4.27 | 4.88 | 8.62 s (f259) | 9.17 s (f275) | X2 | X1, X3, X4 | To the wing, the nearest |
| E06 | O3 > O5 | 5.17 | 8.18 | 12.56 s (f377) | 13.11 s (f393) | X4 | X1, X2, X3 | Other corner? Same rule, |
| E07 | O5 > O2 | 6.0 | 11.95 | 14.26 s (f428) | 15.11 s (f453) | X1 | X2, X3, X4 | and the back line shifts across. |
| E08 | O2 > O4 | 6.93 | 14.45 | 16.39 s (f492) | 16.94 s (f508) | X5 | X2, X3 | Reverse the ball, and the entire |
| E09 | O4 > O3 | 7.77 | 16.47 | 17.52 s (f525) | 18.42 s (f552) | X2 | X1, X3, X5 | and the entire defense adjusts together. |
| E10 | O3 > O1 | 8.73 | 17.95 | 18.93 s (f568) | 19.48 s (f584) | X1 | X2, X3 | adjusts together. |

## Opening (hook A), frame by frame
| time | frames | picture | text |
|---|---|---|---|
| 0.00–0.12 | 0–3 | court, ten players, navy defence with white markers, no title | – |
| 0.12–0.70 | 4–21 | E2A_ZoneFormationReveal: floor bands X1+X2 "2", X3 "1", X5+X4 "2" pop in one after the other on the real positions | ONE PASS. (from 0.25) |
| 0.45–1.65 | 14–49 | dotted ball path O1 > O2 drawn, ball released at 0.85 (f26), caught at 1.40 (f42) | ONE PASS. |
| 0.95–2.95 | 29–88 | gold ring under X1 (on-ball), gold floor arrow X1 closeout 1.05–2.53; pale support line X2 1.02–2.29; bands travel and stretch with the players, fade by 2.15 | WHOLE ZONE SHIFTS. (from 2.0) |
| 1.85–3.45 | 55–103 | thin gold links between the five defenders (connected shape) | WHOLE ZONE SHIFTS. |
| 3.40 → | 102 → | small chip 2–1–2 ZONE, subtitles start with "Into the corner"; E02 released 3.33 without any reset | 2–1–2 ZONE |

Subtitles are hidden while the headline says the same words (0–3.3 s); the narration is not.

Per-event detail (owners, phases, every defender's move start/end, graphic events, narration cues):
`tactical/zone212rot2/E2A_212_RotationEvents.json`.

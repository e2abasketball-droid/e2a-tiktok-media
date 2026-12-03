# QC report: Two screens. Four ways to score (V1, 3 Dec 2026)

Checked on the **rendered files**:
- `e2a-two-screens-four-ways-v1-master.mp4`: 39.99 s, 1080×1920, 30 fps, H.264 + AAC 48 kHz.
- `e2a-two-screens-four-ways-v1-trial.mp4`: 39.70 s.

Status legend: PASS = checked and passed, NOTE = passed with a known minor issue, NOT CHECKED = not verified (no score
invented).

## Tactical (validator `tools/tsfw_validate.py` on the canonical plays + rendered stills)

| Check | Status | Evidence |
|---|---|---|
| Initial alignment matches the source | PASS | `SOURCE-ANALYSIS.md` positions table. Spots snapped to FIBA spots, ±0.5 m (the source diagram is not to scale) |
| Defence verified as 2-1-2 | PASS | validator FORMATION row: X1 / X2 highest, X5 centred and ≥ 1.0 m above X3 / X4 |
| Both screens on the right defenders, legal (stationary, set ≥ 0.1 s before the dribble, on the ball-ward shoulder) | PASS | SCREENS rows, all 4 reads (O2 on X1 0.92 m, O5 on X2 0.82 m, 0 m/s) |
| O1 attacks the correct side, outside the arc | PASS | min 7.01 m from the hoop, ends at the right wing |
| O3 cuts only after X3 commits | PASS | read 1: X3 steps up 4.15 s, cut 4.45 s |
| Read 1 matches the reference | PASS | same formation, screens, O1 route, lift then baseline cut, bounce pass, layup, O5 drifts down |
| Read 2: credible three, feet behind the line | PASS | 7.22 m from the hoop at release (needs ≥ 7.05); nearest defender 2.80 m; O1 set (0 m/s) before the shot |
| Read 3: O5's full move from the screen to the dive, pass lane not through a defender | PASS | path validated, lob lane OPEN, no body overlap (≥ 0.5 m) |
| Read 4: real second rotation, credible extra pass | PASS | X5 rotates on the pass (5.70 s); O3→O5 bounce pass with lane OPEN; 47/47 checks |
| X4 weak-side duty / O4 spacing | PASS | O4 lifts to the weak wing; X4 slides into the lane and helps late in reads 1, 3 and 4 |
| No option shown as guaranteed while a defender can recover | PASS | every label / ring / space graphic is gated by the validator's truth windows (the generator fails otherwise) |
| All 4 reads from the same state | PASS | decision-point check: max difference 4.7 cm (tolerance 6 cm) |

Validator totals per read (passed / warnings / failures):
- Cut: 39 / 0 / 0.
- Three: 33 / 1 / 0. The warning is X2's acceleration: 14.4 m/s², above the warning level but under the 20 m/s² limit.
- Inside: 39 / 0 / 0.
- Extra: 47 / 0 / 0.

## Animation

| Check | Status | Evidence |
|---|---|---|
| Ten players consistent, no teleport, ball always in a hand or in flight | PASS | validator PHYSICS rows (ball speed ≤ 16 m/s frame to frame, 0 orphan frames) |
| No foot sliding, ankles on the engine | PASS | `qc-tactical3d`: planted foot ≤ 0.15 mm/frame, all 4 plays |
| Ball holder's fingertips on the ball | NOTE | 49.7 mm (limit 40) for about one frame at O5's catch of the lob (read 3, 22.1 s). The crop of that frame shows the ball in his hands |
| Shared state across branches, no jumps at transitions | PASS | each rewind runs the play just shown back to ≤ the decision point, then cuts to the next read at the same moment |
| `qc-tactical3d` total | NOTE | 40/41. The only failure is the fingertip line above |

## Visual

| Check | Status | Evidence |
|---|---|---|
| First frame is basketball action, no logo intro | PASS | frame 0 = the 2-1-2 set with players moving. The title is on screen by 0.5 s (checked frame) |
| Four-read promise in the hook | PASS | "2 SCREENS" → "4 WAYS TO SCORE" plus four numbered tabs that pop on "FOUR" |
| Text inside the platform safe areas | PASS | `qc-bounds`: 0 violations in both A and B (every 3rd frame) |
| Key players in frame | PASS | `frame-fit` per shot with the key players: 0 flags except a few-pixel margin on X1 at the end of the set-up (inside the frame) and O1 after his pass at the end of reads 1 and 3 |
| Floor graphics stable | PASS | `qc-floor-flicker`: 0 bad frames (master) |
| Overlaps between labels | PASS (fixed) | in the first render, the "SAME PLAY" stamp overlapped the chip in reads 3 and 4. Fixed, those 2 segments were re-rendered and spliced in (PSNR 45 dB at the joint) |
| Brand | PASS | 2026 logo, navy / gold / white, red only on defensive errors |
| Final extra-pass sequence is the strongest payoff | PASS (editorial) | it is the only slow-motion beat (0.42×), with the "NOW WHAT?" chip and the lane reveal to O5 |

## Audio

| Check | Status | Value |
|---|---|---|
| Loudness master | PASS | −14.7 LUFS, true peak −1.8 dBTP (`qc-video`) |
| Loudness trial | PASS | −14.7 LUFS, true peak −1.9 dBTP |
| Voice | PASS | one Nathaniel take (eleven_v4, 972 cr). The trial reuses it. `narrator.py check` OK |
| Ball-bounce sounds | PASS (by construction) | no sound effects added. The music is the library track `cine-10`, already used in approved reels |
| Mix | NOTE | I did not listen to the master by ear (no audio output here). Levels were measured: music ducked 4 dB under the voice, voice-dynamics `--preserve` |
| Subtitles in sync with the waveform | PASS | word timings from the take's own alignment, corrected against the measured silences (offsets of −0.09 to −0.24 s per line) |

## Retention

| Check | Status | Evidence |
|---|---|---|
| No logo intro, no setup before the hook | PASS | |
| First payoff early | PASS | read 1 starts at 7.5 s, finish at about 11–12 s |
| Each read adds something new | PASS | baseline cut / three / middle / second rotation |
| Rewinds short | PASS | 0.30 s plus the "SAME PLAY" stamp |
| Next question before attention drops | PASS | "But what if…" starts 0.9 s after "Easy finish" |
| CTA short | PASS | content CTA 2.6 s, over the moving outro |
| Loop | PASS | the outro eases back to the frame-0 framing |
| Real retention numbers | NOT CHECKED | only available after publishing |

## Not done / limitations
- The fifth read (kick-out to O4) is documented, not animated.
- Brief items deliberately reduced to stay readable:
  - no screen-impact sound accent;
  - no rewind "whoosh";
  - the rewind is a 0.3 s backward scrub with a "REWIND" mark, not a full effect.
- Analytics are Instagram only. Completion, rewatch and follower conversion are not available.

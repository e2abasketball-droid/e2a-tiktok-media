# QC report: E2A Basketball — The 1-3-1 Zone Explained (9:16 master)

Master `E2A_The_1_3_1_Zone_Explained_9x16_master.mp4`: 1080x1920, 30 fps, H.264 + AAC, **50.63 s, 1,519 frames**, 18.3 MB.
NOT published.

## Technical (measured)
| Check | Result |
|---|---|
| Duration target 48-52 s | 50.63 s ✓ |
| Loudness (EBU R128) | -14.0 LUFS integrated, true peak -1.4 dBTP, LRA 4.0 LU ✓ |
| scripts/qc-video.py | PASS, 0 warnings |
| scripts/qc-floor-flicker.py | 1,519 frames, 0 bad; frozen hold 29.8-32.6 s: no blinks |
| Frame count after chunk concat | 1,519 = 50.62 s x 30 (concat filter, not `-c copy`) ✓ |
| Trial variant | 3 % zoom + grade + voice EQ, SSIM 0.64 vs master, -14.4 LUFS, TP -1.5 dBTP |
| Hook B preview | 3.97 s, -14.4 LUFS, TP -2.8 dBTP |

## Tactical (tools/z131x_validate.py: 29/29 PASS)
Every on-screen claim is checked on the real tracks:
- Spacing >= 0.55 m in all four plays (min 0.72 m); top speed 5.81 m/s (tail sprint).
- 1-3-1 shape: chaser highest, tail lowest near the rim, wings on both sides, middle centred.
- SIDELINE TRAP: X1 1.07 m and X4 0.94 m from O2; ball 5.6 m off centre.
- CORNER TRAP: X5 1.07 m and X4 1.10 m from O3; chaser released (3.75 m).
- DENY THE ESCAPE PASSES: X1 1.14 m from lane O3-O2, X3 0.29 m from O3-O1, X2 0.81 m from O3-O4.
- 2 ON THE BALL (X1, X4), 4 VS 3 AWAY FROM THE BALL.
- FLASH MIDDLE: catch at the FT area, nearest defender 1.61 m.
- Both reads identical before the decision (max difference 0.0 m), so the rewind is exact.
- OPEN CORNER THREE: O4 behind the line (corner), nearest defender 2.53 m at release; the tail stays home (y 2.1 m).
- BEHIND THE TAIL: O3 closer to the rim than X5 (1.91 m vs 3.29 m), nearest defender 2.98 m at the catch; layup.

## Graphics / animation / camera (visual review of stills and contact sheets)
- One fixed court orientation, one Tactical Master Camera for every collective phase; both corners visible in every master-camera frame.
- One protagonist per moment: the responsibility map fades out before the first movement; the cyan diamond hides when the lane-denial lines appear.
- Colour grammar respected: cyan responsibility, gold tail, red traps/lanes, green opportunity, yellow solid offensive arrows, white dashed ball.
- Fixed during QC: CHASER label was hidden under the ball handler (moved to the side); the trap hull did not appear on the frozen trap state (engine rule now documented); the full 1-3-1 map now stays until the title "1 CHASER · 3 ACROSS / 1 TAIL" is read.
- Playback speeds 0.5-1.23x in action, holds and two short REWIND-tagged rewinds.

## Audio
- ONE continuous Nathaniel take (eleven_v4), never regenerated. Sentences untouched; 8 breaths (+9.1 s) only at sentence pauses confirmed by Scribe and silencedetect, filled with the take's own room tone.
- Scribe transcript of the take = the script word for word.
- Music: original E2A bed, ducked, no ball-bounce or sneaker SFX.
- **Limitation: I cannot listen. Perceptual listening (naturalness at the breaths, music balance) still needs a human check.**

## Comprehension with no sound
Subtitles from the real word timings (30 groups), on-screen titles carry every key idea: ONE DEFENDER / TWO CORNERS / 1-3-1 ZONE / PRESSURE THE BALL / COVER THE SIDES / PROTECT THE PAINT / BOTH CORNERS / SIDELINE TRAP / 2 ON 1 TRAP / CORNER TRAP / DENY THE ESCAPE PASSES / BUT THE TRAP IS ALSO ITS WEAKNESS / 2 ON THE BALL / 4 VS 3 / OPEN MIDDLE / FLASH MIDDLE / OPEN CORNER THREE / BEHIND THE TAIL / HIGH RISK. HIGH REWARD.

## Known limits
- The camera is width-limited (both corners always in frame), so the players are small on a phone; the overlays carry the reading.
- The first REWIND (sideline-trap state) runs fast (about 5.7x backwards in 0.75 s); it reads as an editorial rewind tag.

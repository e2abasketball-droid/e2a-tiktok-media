# V2 error report and QC (Stack Pick-and-Roll Remastered V2)

## Errors found and fixed during V2
| # | Error | Root cause | Fix |
|---|---|---|---|
| 1 | X1 recovery too long and unrealistic (V1) | hand waypoint path, fixed end spot, 0.26 s + 0.30 s holds | E2A Compact Screen Recovery (variant C), see V2_RECOVERY_DATA.md |
| 2 | First sim: no screen contact | defender trailed the ball from the start | guard target until free, navigation only near the screener's body |
| 3 | Sim went under the screen | target pulled him to the rim side | over-the-top ball-side waypoint until past the screener |
| 4 | Acceleration spikes ~31 m/s² | stop against the O1 projection | rear-hip target always after free; peak now 10.4 m/s² |
| 5 | Read-A passing lane blocked (0.49 m) | trailing on the rim side | trail on the high side (side −0.4): lane A 0.93 m, lane B 1.03 m |
| 6 | Roll shot at 0.055x speed (assert) | screen shot used 1.8 s of play, leaving 0.18 s for 3.2 s of voice | screen ends at x1rec + 0.1 (roll 0.16x) |
| 7 | Titles over the backboard | camera fit only on the rim | fit on rim + backboard top (SAFE top 0.25), titles at y 120 |
| 8 | ROLL TO THE RIM / SHOOTING THREAT tags touching | O5 and O2 close on screen | roller tag below the player (`dy` 70) |
| 9 | DEFENDER HELPS chip never shown | chip start after its end (word timing) | chips on play timing: HELPS 0.05–0.6, SPACE OPENS to pass + 0.25, PASS TO THE SHOOTER to the make |
| 10 | +3 on screen only 0.22 s | read-A cut too late | read A starts 0.3 s earlier; +3 visible 0.5 s, still before the read-B line (assert) |

## QC results (master)
- Format: 1080x1920, 30 fps, 30.2 s, AAC 48 kHz. Loudness −14.0 LUFS, true peak −1.5 dBTP.
- Tactical validator 60/60 (55 V1 checks + 5 X1 recovery checks).
- Audio gap audit: only natural punctuation pauses (A/B), no abnormal gaps (C–F = 0). Same take as V1, 0 credits.
- Floor flicker: play shots within normal values; flagged frames only in the logo reveal (same as V1).
- Camera framing check: all required players (and rim) inside the safe area in every shot.
- Shot contest: X2 is 1.90 m from O2 at the release (late closeout). The shot is not labelled "open" or "contested".
- Scores: +3 and +2 appear only after the visible make; the shooter's feet are behind the line (validator).

## Known limits (not fixed)
- X5 hip twist 1–2 frames (48–53°, threshold 45°) at play 4.93–5.03 s during the show (inherited from V1).
- The screen-impact shot is a tight camera: the SCREEN tag is partly hidden by bodies for a few frames.
- The X1 recovery is a kinematic model (no physics contact); the 0.4 s fight is a speed cap, not a collision.

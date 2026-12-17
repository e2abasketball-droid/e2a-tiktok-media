# QC — How the 2-3 Zone Really Works (V1, 7 Dec 2026)

Master `E2A_How_The_2_3_Zone_Really_Works_9x16_master.mp4`: 1080x1920, 30 fps, H.264, 38.33 s (target 35–38, max 42).

| Area | Check | Result |
|---|---|---|
| Tactical | `tools/z23_validate.py` (brief sec. 45: ball sequence, 2-3 shape, ball-side responsibility, X1 wing / X3 corner / X2 right wing / X4 right corner, X5 in the lane, no man-to-man, no extra actions) | 48/48 PASS |
| Tactical | `npx tsx scripts/test-play.mts` on z23-main | 41/42 — the failing check is "every defender guards an attacker" (man-to-man rule, not applicable to a zone) |
| Tactical | Ball sequence O1>O3>O5>O3>O1>O2>O4>O3>O2>O5>O4>O1 = reference (tracked catches 0.63…9.73 s) | PASS |
| Animation | `qc-body-twist33` (hips vs feet) | 0 offence; defenders 44 transient frames (1–4 fr each, max 75°) at sharp direction changes. Same class as Box Elevator V2 (25 fr, max 88°). turnStepsThr 0.3 only cut it to 35, not re-rendered |
| Animation | Closeouts | only 3 real closeouts (X1 12.75 s 4.0 m, X2 14.19 s, X4 17.07 s); the rest are shuffles/adjust steps |
| Visual | `qc-render-tech` | format, black, freeze, audio, bounce SFX, missing textures: PASS |
| Visual | `qc-floor-flicker` | 0 bad frames |
| Visual | `tactical_framing.py check` (10 players + ball + rim) | All master-camera shots OK (O4/O5 corners near the edge, inside). Hook shots: O2/O4 cut/out on purpose (tighter ball-side hook camera, same for WRONG and RIGHT) |
| Audio | EBU R128 | master −14.7 LUFS, TP −1.6 dBFS, LRA 3.6; trial −15.1 LUFS, TP −1.0 |
| Audio | No bounce, no impacts | music `drive_a` --no-sfx --soft-edges |
| Trial | `scripts/trial-variant.sh` | SSIM 0.64 vs master (< 0.95) |
| Silent test | Watched with no audio: labels carry the story (YOUR ZONE IS IN TROUBLE → WRONG / MOVE AS ONE → 2 UP TOP / 3 BEHIND → BALL TO THE WING / EVERYONE ADJUSTS → BALL TO THE CORNER / THE BACK LINE ROTATES → REVERSE THE BALL / SAME RULES. OTHER SIDE. → FIVE DEFENDERS. ONE CONNECTED DEFENCE.) + burned-in subs | PASS |
| Simplicity | One protagonist effect per moment (ring + structure lines always, one pass line, red trails only in WRONG and the replay, side tint only wing/corner) | PASS |

## Known limits / deviations
- Camera elevation: master camera tilt 40° from vertical (= ~50° elevation), not the brief's orientative 65–80°. Higher elevations made the players too small in 9:16 because the frame is width-limited by the corners.
- Voice take: the first long direction tag was read aloud by eleven_v4 (0–5.1 s of the raw take); it is cut out, not in the reel. Lesson: keep v4 tags short.
- Off-ball attackers: subtle idle only.
- Hook B was a 4.3 s test preview only (same take); Hook A kept as the main hook. No retention data invented.

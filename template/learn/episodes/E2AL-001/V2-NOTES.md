# E2AL-001 V2 (2026-12-09): ball-handling corrections

Owner review: 3:15 wrong dribble hand; 4:03 and 4:20 the player moves with the ball without bouncing.

| Time | Play | Problem | Cause | Fix |
|---|---|---|---|---|
| 3:15 | c5-drive O3 | right-hand drive, X1 on his right | playkit `dribble()` never set a hand (always right) | `auto_hands()` → left hand |
| 4:03 | c7-full O3 (game speed) | ball held at the chest during the whole drive (travel), right hand | v33 arm timeline: the catch's 'pocket' key (+0.42 s) came after the dribble start (catch → 0.4 s fake → drive), so the bounces were never shown | `dribbleGuard` + left hand |
| 4:20 | c7-full O3 (replay) | same as 4:03 | same | same |
| 3:31 (extra) | c6-b-drive O2 | same pocket bug (ball carried) | same | `dribbleGuard` (right hand stays, defender behind / on the left) |

Unchanged: script, voice, music, mix (audio bit-identical to V1), look, duration (294.66 s), the other 15 plays (byte-identical JSON apart from the `dribbleGuard` flag, which is a no-op without a dribble).
Frame comparison with V1: changes only at 195.8–199.7 s, 210.6–218.3 s (sub-visible, ≥ 45 dB), 243.7–245.5 s and 259.5–272.0 s.
Master V2: e2a-learn-masters `e2al-001/E2AL-001_How-to-Attack-a-2-3-Zone_16x9_1080p_master_V2.mp4`, sha256 623258e0…, −14.2 LUFS, peak −4.0 dBFS, 0 black frames. V1 is kept next to it.

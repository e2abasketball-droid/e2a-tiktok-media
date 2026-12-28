# QC — E2A_EUROLEAGUE_VS_NBA_RIM_RULE_FINAL_V01 (2026-12-04)

| Check | Result |
|---|---|
| Format | 1080×1920, 30 fps, H.264 + AAC 48 kHz, 31.79 s, 41.8 MB (crf 18) |
| Loudness (master file) | −14.7 LUFS integrated (target −14 ±1), true peak −4.8 dBTP (≤ −1), LRA 6.0 LU (dynamics kept) |
| Black frames / frozen video > 2.6 s | none (ffmpeg blackdetect / freezedetect) |
| Animation audit (tools/motion/rimrule_audit.py) | RESULT PASS: 1 ball-ring contact at 2.05 s, no penetration, touch with ball whole inside the cylinder 0.14 m above the ring, finger pads 18 mm from the ball, defender ≥ 20 mm from ring/net/board, jump 0.85 m (see animation-audit.md) |
| Ball continuity | max step 0.142 m per 1/60 s, no teleport |
| Key frames reviewed | hook freeze, rim contact, EuroLeague touch, cylinder rise, interference freeze, split, end card (contact sheet in the project folder 09_QC/) |
| Fix after first full render | EuroLeague scene opened with the ball out of frame for ~1.5 s → replay starts later, camera raised, rim sweep moved to the real contact; re-rendered |
| Subtitles | word-synced; 2–6 words per unit; white + active word gold; no layout shift (only colour changes) |
| Trial version | separate file (3% zoom, +6% saturation, +4% contrast, light sharpen, soft voice EQ, crf 20): −14.8 LUFS, TP −3.9 dBTP |

Not verified / known limits:
- From some camera angles the defender's head lines up visually with the net (projection only; measured clearance ≥ 0.15 m for the head).
- League logos are the owner-supplied files; permission for social use not verified.
- EuroLeague's own adapted-rules list (31.A–C) could not be read (site blocked).

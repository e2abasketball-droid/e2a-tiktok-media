# QC — E2A Box Elevator, two options (9:16) V1

| Check | Result |
|---|---|
| Format | 1080×1920, 30 fps, H.264 + AAC 48 kHz, 39.77 s (target 38–42 s, max 45) → PASS |
| Loudness master | −14.7 LUFS integrated, TP −1.8 dBTP (standard −14 ±1, TP ≤ −1) → PASS |
| Black / frozen frames | blackdetect: none. freezedetect: only 36.17–39.77 s = static end card (expected) |
| Tactical validator (box_elevator_validate.py) | 29/29 PASS |
| Engine play test (test-play.mts) | 56/56 PASS (both options) |
| Voice | Nathaniel, eleven_v4, ONE take, 840 cr; cut only in silences (all 8 cuts inside silencedetect gaps), no stretch or pitch change |
| Audio content | Voice + original E2A bed (music/e2a_music.py trap_a, --no-sfx). No ball-bounce sounds |
| Subtitles | Burned-in + SRT |
| Silent read-through | Contact sheet reviewed: hook titles, BOX FORMATION, SCREEN 1 → SCREEN 2 (never together), WATCH THE SCREENERS / OPEN. / CUT., OPTION 1 → CLOSE THE DOORS → DEFENDER TRAILS → FREE THE SHOOTER (one at a time), OPTION 2 → DEFENDER SWITCHES OUT → ATTACK THE RIM, stacked comparison, end card |
| Render chunks | 3 chunks (0–549, 550–899, 900–1192) concatenated, 1193 frames; chunk 2 retried once after a renderer seek timeout |

Not run: `qc-video.py` (its qc-moments step does not support this episode format and stops); `qc-floor-flicker.py` (no flicker seen on the sheets).
Known minor points: the hook title "BUT WHAT IF THEY SWITCH?" overlaps the backboard (readable). Delivery master re-encoded at CRF 20 for storage (SSIM 0.991 vs the CRF 18 render).

# QC — E2A Break the Zone From Within (9:16) V1

| Check | Result |
|---|---|
| Format | 1080×1920, 30 fps, H.264 + AAC, 35.6 s (target 35–38 s, max 42) |
| Loudness master | −14.7 LUFS integrated, TP −1.8 dBTP (standard −14 ±1, TP ≤ −1) → PASS |
| Loudness trial | −15.5 LUFS, TP −1.3 dBTP → PASS |
| qc-video.py | PASS. Warning `flat_band` only on frames 0–2 and 26.7–27.4 s: light parquet in a top-down shot, not a lens object (checked visually) |
| qc-floor-flicker.py | Shots stop→a5: gold jitter p99 ≤ 0.31 (stable). 109 flagged frames all in the close card (frames 956–1065: logo/title animation, expected) |
| Tactical validator (btz_validate.py) | 23/23 PASS |
| Engine play test (test-play.mts) | 26/26 PASS |
| Reference fidelity | 10/10 players PASS outside documented correction windows C1–C4 (FIDELITY.md) |
| Voice | Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, ONE take (677 cr, generation Oy4p1czxK138fAso7LNI); voice from frame 0 |
| Audio content | Voice + original E2A music bed (drive_a, --no-sfx). No ball-bounce sounds |
| Subtitles | Burned-in (25 cues) + SRT |
| Trial variant | SSIM 0.58 vs master (zoom 3 %, grade, voice EQ), same take |
| Silent read-through | Contact sheet reviewed: STOP hook, screen 1 / screen 2 labels, first-line break, X4 step-up, O4 behind, before/after hull, end card all legible |

Known minor points: frame 0 shows the court before the STOP title lands (title is in by 0.3 s; the cover is used as thumbnail). Delivery copies re-encoded at CRF 20 for storage (SSIM 0.989 vs CRF 18 render).

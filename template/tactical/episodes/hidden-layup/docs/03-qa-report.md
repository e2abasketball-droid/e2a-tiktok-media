# The Hidden Layup: quality report (deliverable M)

Master `e2a-hidden-layup-blob-v2-master.mp4`: 1080x1920, 30 fps, H.264 CRF 16, AAC 224 kbps 48 kHz, 27.99 s. Not published.

## Checks run on 2026-11-28

| Check | Result |
|---|---|
| Tactical validator `tools/hidden_layup_validate.py` | PASS: 71 pass, 10 warnings, 0 fails. Warnings are accelerations of 10.7 to 13.7 m/s² (limit 14), all at hard cuts or plants |
| Brief anchors | All ten T0 anchors reproduced exactly; K0 to K7 within 0.015 m |
| FIBA throw-in and screens | PASS (see `01-reference-report.md`) |
| Skeleton motion validator `tools/motion/motion_validate.py` | 22 flags (Shuffle V2 had 8). Most are 1 to 2 frame "root outruns the stride" spikes at starts and plants; 3 are in the pre-roll fly-in. X2 shows a long "pelvis low" flag, which is his defensive stance; O4 has a 2-frame pelvis pop as he goes into the catch. Not fixed in this version |
| Frame-fit (key players per shot) | Clean except the first frames of camera moves (screen 2, replay); camera fixes applied for O5 and O1 |
| `qc-video.py` (16 LUFS E2A narrator standard) | PASS: -16.0 LUFS, true peak -1.8 dBTP. 1 transient warning at 6.67 s: the overhead-to-3/4 camera swing into shot 03 (checked frame by frame, no glitch) |
| `qc-floor-flicker.py` | 0 bad frames out of 837, no blinks |
| Audio | Voice + cine-03 music bed only. No ball-bounce or other SFX |
| Logo | 2026 E2A Sports Academy logo from `src/brand.ts` |
| Subtitles | 10 cues from the word timings of the take |
| Narrator | Nathaniel, eleven_v4, one new take, 585 credits |

## Unresolved limitations

* No Blender scene (deliverable E): Blender is not installed in this environment.
* The defence is Class C (designed). The reference footage is too small to read the real coverage.
* The hook and the cut use close follow cameras; bodies overlap in frame and the cut reads best on the second watch. The overhead replay is the clean read.
* At 13.9 s a near-camera player crosses the lower left of the frame.
* "INBOUNDER" pin in shot 07 sits next to the backboard.
* Skeleton motion flags above.
* Same concept as the BLOB screen-the-screener reel published on 21 Nov; this is the new V2 the owner asked for.

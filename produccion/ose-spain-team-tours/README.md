# E2A × OSE Barcelona — Spain Team Tours V001 (real-footage documentary reel)

Code only. Footage, founder voice takes, music, fonts and partner logos are NOT in this public repo
(they live in the private project folder `E2A_X_OSE_SPAIN_TEAM_TOURS/V001/`).

- `edit/timeline.py` shots + voice placement (frame-snapped, lip-synced A-roll) · `grade.py` per-clip LUTs (natural look)
- `edit/build_pic.py` graded 1080×1920/30 fps intermediate, **tagged BT.601** (untagged YUV is decoded as BT.709 by Chrome → oversaturated warm tones in Remotion)
- `edit/words.py` word timings from the real takes · `cues.py` on-screen caption system (white + orange hierarchy, negative-space placement, cue windows snapped to cut frames) · `make_srt.py`
- `edit/mix.py` + `master.sh` voice-first mix, fixed gain + limiter to −14 LUFS / ≤ −1 dBTP
- `remotion/` caption, title, logo lock-up and end-card components (Montserrat VF, OFL; put the font in `public/fonts/Montserrat-VF.ttf`, logos in `public/logos/`)
- `qc/` safe-zone check, frame-exact lip-sync check, local Whisper STT, grid sheets

Lessons: snap caption windows to the picture's frame rounding (a 2.78 s cue showed one frame over the next shot);
place a cut after the last word of a caption, not inside it; verify colour by diffing a caption-free band of the
render against the graded intermediate.

# E2A × OSE Video 02 · V002 "The European Challenge" (code only)

Footage, voices, music and renders are NOT in this public repo (project files only).
- `tl2.py` shot lists A (19 shots, 37 s) / B (21 shots, 34 s), voice cut points for the hybrid A
- `build2.py` per-shot measured grade (WB + exposure) + filmic 3D LUT, real 59.94 slow motion via fps filter (no interpolation)
- `vclean2.py` founder voice restoration from the original lav channel: declip -> DeepFilterNet3 (natural/balanced/max) -> EQ, de-ess, comp
- `mattes.py` YOLO11x-seg person+ball mattes (guided filter) for depth typography / adaptive subtitles
- `gfx2.py` titles, depth text, pass tracking line, logo reveal, Spain map, pillars, adaptive subtitles, end card
- `mix2.py` voice bus, bar-aligned music edit, transient-softened ambience bed, ducking, master -14 LUFS / TP <= -1
- `events_*.json` E2A Sound Design Library events (tools/audio/e2a_sound_events.py), gate PASS
Not published. Minors' image permissions pending.

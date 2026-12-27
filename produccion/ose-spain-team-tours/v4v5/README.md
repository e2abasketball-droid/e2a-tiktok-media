# OSE Spain Team Tours: V004 Premium Documentary + V005 Advanced Cinematic Motion (27 Dec 2026)

Code only. No footage, frames, voices, music or player data here (public repo). Delivered files live in the project's private
folder `E2A_X_OSE_SPAIN_TEAM_TOURS/V004/`, `V005/` and `V004_V005_comun/` (report, stems, tests, QC).

Pipeline (work dirs /tmp/ose4 and /tmp/ose2 are ephemeral; V002/V003 code in ../v2v3 provides the grade cubes, source resolver,
Remotion project and the v3fx compositor):
1. `scripts/voice_edl.py`: shared narration edit on the restored founder takes (no TTS, no speed or pitch change; splices only in
   silences; gaps between narrators 150-250 ms). `words_edit.py` = word times of the edited voice (Parakeet, energy-snapped).
2. `scripts/music_edit4.py`: downbeat re-edit of the owner's reference track (big hit on "thousands", climax on the final swish).
3. `scripts/tl4.py`: common shot list (1050 frames, 30 fps) + checks (on-camera shots inside one audio segment, every voice splice
   under B-roll). `build4.py` renders graded shots; `fx_board.py` = tracked privacy blur of the names column on the whiteboard.
4. `scripts/cues4.py` / `cues5.py`: subtitles and titles for V004 / V005 (Remotion comps V4 / V5, `remotion_src/`).
5. `scripts/fx5.py`: V005 VFX (plane tracking, person mattes, roto transitions, route/marker, floor and wall text, whiteboard schema,
   speed ramp). `pic5.sh` assembles the V005 picture. `testC.py` = SPAIN painted on the court (test C, metric floor homography from
   two court vanishing points). `tests_out.py` = SPAIN A/B/C test clips.
6. `scripts/mix4.py OUTDIR [sfx_sum.wav]`: voice bus, music automation, voice-band carve, light sidechain, 4x-oversampled limiter
   (-14 LUFS, TP -1.3 dBTP). V005 SFX: `config/events_v5.json` -> `tools/audio/e2a_sound_events.py render` -> `e2a_audio_gate.py`
   (PASS). No ball-bounce sound (owner rule).
7. QC: `stt_master.py` (Parakeet + Whisper on the delivered masters, incl. last 10 s), `grid.py` contact sheets, `stills.py`.
`v3_patch/v3fx.py` = V003 compositor with the word-box clamp fix used here.

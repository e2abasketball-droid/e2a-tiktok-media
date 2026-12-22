# E2A Coaching Lab 00N — <Drill name> (episode template)

Copy `template/tactical/episodes/coachinglab/cl001/` to `cl00N/` and adapt, in this order:
1. `plays_cl00N.py`: PEOPLE, CAST per phase, one CLPlay per phase (hook mistake, drill rep, progression). Write tracks with
   `flow()`; a phase toward the other basket is written mirrored (`mirror_pt`) and rendered with `mirror_cam`.
2. `tools/cl00N_validate.py`: drill rules (spacing, timing, defender reactions, continuity between phases ≤ 3 cm) + generic checks. PASS first.
3. `voice/script.json` (English, short phrases, numbers as words) → `tools/narrator.py params` → ONE take → real STT on the uploaded file → `voice/words-stt.json`.
4. `cl_edit.py`: chunk cuts at silence midpoints, editorial pauses on freezes, total 50–60 s.
5. `_gen-cl-plates.py` (shots, cameras A/B, overlays) → flat + look2 preview stills → chunked plates render.
6. `_gen-cl-cinematic.py` (titles per beat, IF/THEN chips, logo stamps, white subtitles).
7. `_make-cl-audio-spec.py` → `tools/audio/e2a_voice_first_mixer.py` (pick B) → `e2a_sound_events.py render|mix` → `e2a_audio_gate.py`.
8. `final-cl00N.sh` (cinematic render + mux) → QC (`scripts/qc-video.py`, `qc-floor-flicker.py`, loudness, STT of the last 10 s, contact sheet) → V002 fixes → MASTER.
9. Docs: SCRIPT, DRILL_GUIDE, QC, `E2A-CL-00N.drill.json` (copy `drill.template.json`).

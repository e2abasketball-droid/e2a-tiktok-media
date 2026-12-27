# Episode with two worlds (v3): what changes against the steps below

Copy `cl001v3/` instead of `cl001v2/`, then follow the same nine steps. Extra:
- **Plays:** the game mistake and its continuation in practice are ONE play (after the mark `FREEZE` the players bring the ball back to the coach), so the shift can go from one world to the other.
- **Coach:** person 9 / id `O4`; `sign(play, 'stop' | 'point', from, to, at=...)`. After `bodies.py`, run `tools/gev2/pieces/coach_signs.py` once per fresh body file.
- **Film:** `world='game'` only for the first shots, `L.world_shift(...)`, then `L.panel()`; `L.drill_title()` for the wall. Look at every 4th frame of the shift.
- **Sound:** `START` = second of the track's drop minus second of the middle of the shift.
- After an engine change that only touches some frames, export with `--keep`.

---
# E2A Coaching Lab 00N — how to make an episode (v2)

Copy `template/tactical/episodes/coachinglab/cl001v2/` to `cl00N/`. In this order:

1. **Mechanics on paper first** (`DRILL_GUIDE.md`): who starts where, who has the ball, how a rep starts, how it ends, who goes where. A gap here becomes a wrong film.
2. **Script**: about 145 words for 50 s. Every sentence tells the coach what to do. One take, then real speech-to-text → `voice/words-stt.json`.
3. **Plays** (`plays.py`): the right rep, one play per mistake **with the same start**, the progression. People keep the digit of their id when they change team. At least 1.5 s of play before the action.
4. **Validator** (`tools/cl001v2_validate.py` is the example): every claim of the voice becomes a rule on the plays. All PASS before any picture.
5. **Bodies**: `python3 tools/gev2/bodies.py <plays> --out DIR`, then read the judges. A lay-up needs room: finish about 0.7 m beside and 0.4 m in front of the rim.
6. **Film** (`film.py`): `L.see()` finds the camera, `L.shot()` writes the shot with its reason, `L.title()`, `L.layer('roles', ...)`, `L.subtitles()`. Lint 0 FAIL.
7. **Stills** of every shot (`tools/gev2/edit_frames.py`), correct framing, **then** `--step 2` draft, look at consecutive frames, then the full render (it reuses the draft pictures).
8. **Sound** (`audio.py`), audio gate PASS, last 10 s of the master through speech-to-text.
9. QC report, comparison with the version before, `drill.json`, delivery. Publishing only on an order of the owner.

---
# v1 steps (older engine)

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
- Full-court pictures: `whole=True` in `L.shot` (light and floor graphics reach the other baseline). Start the picture close and pull out; never open on a full-court view with tiny players.

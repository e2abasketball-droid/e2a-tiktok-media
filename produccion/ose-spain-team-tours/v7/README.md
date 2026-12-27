# E2A × OSE Barcelona — Spain Team Tours V007 Final Signature Campaign (code only)

Owner brief 27 Dec 2026: keep V006, change only two things. Delivered 27 Dec 2026, **unpublished**, in the private project folder
`E2A_X_OSE_SPAIN_TEAM_TOURS/V007/` (master, stems, effect clips, tests, report `INFORME_V007.md`). No footage, voices, music,
fonts or partner logos in this public repo.

## 1. "...a new basketball CULTURE" (Adrià, A02)
- V006's chain faded the last 60 ms of the phrase file, swallowing the final vowel (it runs to ~5.82 s in the recording).
- `scripts/culture_tail7.py` rebuilds the phrase **from the same recording only**:
  - V006 samples are bit-identical up to 5.7427 s.
  - The chain fade is divided out exactly (float samples).
  - A 15 ms equal-power crossfade joins the longer isolation of the same take, processed with the closest copy of the V006 chain
    and aligned on the vowel.
  - `voice_edl7.py` ends it with a 40 ms fade on the natural decay. The result is +90 ms of real vowel; beyond 5.84 s there is only
    hall noise.
- Marcos and everything after him: +4 frames (0.133 s), samples bit-identical.
- Music is untouched; its automation moved with the voice.
- Picture: s3e +4 f (B-roll before Marcos), s7b −4 f so the music cut at 27.3 s stays.
- Subtitles shifted +0.133 s. The "becoming" caption and the BETTER title are tied to the spoken words.

## 2. THE COURT BECOMES THE DESTINATION (replaces the globe, 5.33–7.47 s)
- Real black court lines grow from two points of the restricted-area arc into the Iberian coastline (Natural Earth 1:50m).
- The arc itself closes the outline along the Pyrenees.
- A thin orange air-route arc lands on Barcelona's real coordinates.
- Engine: `tools/e2a_premium/court_map/` (see its README).
- Variant A chosen over B (bigger, crosses the lane line) and C (French stubs, imperceptible, kink).

## 3. QC fixes found in V007
- A duplicated first frame on the final 0.5x shot (s8b, inherited from V006). `build7.py` now uses `setpts=(PTS-STARTPTS)/speed`
  and the in-point moves one source frame earlier, so frames 1+ are identical to V006.

## Order
`culture_tail7.py` → `voice_edl7.py` → `tl7.py` → `build7.py` → `fx7.py` (V006 effects re-timed) → effect s2b (court_map
`render_tests.py A`) → `pic7.sh` → `cues7.py` → `mix7.py` → Remotion composition `V7` (`remotion_src/Root.tsx`, component MainV6
from `../v6/remotion_src/v6/`) → mux (see V006 README) → `qc_frames7.py`, `stt_master7.py`, `tools/audio/e2a_audio_gate.py`.
Paths under `/tmp/...` are the ephemeral work dirs.

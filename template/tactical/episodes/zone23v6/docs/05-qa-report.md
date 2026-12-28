# 05 · QA report (quality gates 1–10)

Master `e2a-how-to-beat-23-zone-v1-master.mp4`: 1080×1920, 30 fps, H.264 CRF 16, AAC 224 kbps 48 kHz, **28.79 s**,
40.2 MB, sha256 `870257ba0603f37cf3110337eacb595aaca2fde97461feff1ef7d5c0517fb022` (render file; the project-folder
copy may read differently because the folder adds metadata). Alternative hook: `e2a-how-to-beat-23-zone-v1-hookC.mp4`
(see the bottom of this report). Master A published by owner order on 2026-11-29 (see the end).

## Process actually run (brief Part 23)

1. Research: reference audit (`01`), Coach's Clipboard verified; three other sources unreachable (marked NOT VERIFIED).
2. Historical analytics from Metricool (read-only) → Knowledge Hub `docs/content-intelligence/` (snapshot 2026-11-28).
3. Three scripts, data-based choice (`02`).
4–5. Common state + 3 branches, tactical validator **PASS 90 / 3 warn / 0 fail**, iterated until clean (`03`).
6. Motion: Motion Engine V4 (`v4`, `realism 3`, `v33` compile, catchV2, squareUp, handBallClear, capLeg 0.93); motion
   validator run on the solved skeleton of every branch (below).
7. Fixed-camera diagnostic, 51.7 s, reviewed on frames (catch, release, step-up, bounce pass, layup, collapse, kick, closeout).
8. Cameras: grid-searched per shot (`fit-search.mts`), then `frame-fit.mts` per shot with the players each shot is about.
9. Narration: ONE Nathaniel take (eleven_v4, 637 cr) containing the alternative hook; `narrator.py check` OK.
10–11. Graphics + edit generator `_gen-zone23-v6.py`; review stills at half scale → fixes (chips moved off the players,
   recap camera lowered under the text, recap arrows replaced, logo moved off the players).
12. Audio: voice chain `--preserve`, licensed E2A cine-09 fitted so its hits land on SHOOT / DUMP / KICK (onset percentiles
   99.9 / 98.7 / 100), mix -16 LUFS.
13. First full render → 14. review: QC found a 1-frame render glitch at frame 232 (a vertical tile seam) →
15. frames 225–240 re-rendered and spliced → 16. final file re-checked (0 warnings).

## Automated checks on the final file

| Check | Result |
|---|---|
| Tactical validator | PASS 90 / 3 warn / 0 fail (`validation/zone23v6-tactical-validation.md`) |
| Motion validator (solved skeleton, 60 Hz) | shoot 2, dump 8, kick 4 one-frame defects; **max planted-foot slide 0.018 m (limit 0.02)** in all branches; list below |
| `qc-video.py` (16 LUFS config) | **PASS**: 1080×1920, 30 fps, h264/aac, 28.79 s, -16.0 LUFS, true peak -1.5 dBTP, **0 warnings** (first render had 1 transient = the glitch, fixed) |
| `qc-floor-flicker.py` | **0 bad frames / 861**, 0 blinks in all 4 frozen spans (2 luma dips in the choose shot are the planned camera push and the lanes fading in) |
| `frame-fit` (every 3rd frame, per shot) | 0 flagged frames in hook, zone, here, dump, kick, close; 3 frames each in choose / shoot / recap **during the first camera move into the shot** only |
| Basket orientation | every camera yaw in [-40, 0]: basket at the top in every shot |
| Narrator | Nathaniel 9rR45HW0vcBmpCbkc4m9, eleven_v4, one take, never regenerated; silences inserted only between lines |
| SFX | none: no bounce sound, no crowd, no whooshes; music = licensed E2A `cine-09` |
| Subtitles | `e2a-how-to-beat-23-zone-v1.srt`, 9 cues from the word times (Scribe drift corrected); burned-in captions follow the same words |

## Quality gates

| Gate | Status | Evidence / honest limits |
|---|---|---|
| 1 Data integrity | **PASS** | only Metricool data actually read; YouTube = empty, ad spend unverifiable, durations partly inferred — all marked in `calidad-datos.md` |
| 2 Tactical truth | **PASS** | each read follows a modelled defensive reaction (X4 stays / steps up, X5 collapses); validator truth windows gate every on-screen claim |
| 3 Physical continuity | **PASS** | speeds ≤ 5.2 m/s, accel ≤ 13.3 m/s², no overlaps, no ball teleport, OPEN passes, same common state in every branch |
| 4 Animation quality | **PASS with known limits** | no foot sliding over 2 cm; 1-frame defects listed below (leg overreach, two pelvis pops on O5 in the dump); not motion capture |
| 5 Visual storytelling | **PASS** | 9 shots, each adds one idea (problem, structure, solution, conflict, 3 reads, recap, rule) |
| 6 Audio quality | **PASS (machine)** | correct narrator, -16 LUFS / -1.5 dBTP; phone-speaker listening NOT done by a human |
| 7 Graphics accuracy | **PASS** | overlays are bound to players / real play times; floor-flicker 0 bad frames |
| 8 Export validation | **PASS** | 1080×1920, 30 fps, 28.79 s, plays in ffprobe/ffmpeg end to end |
| 9 Editorial review | **PASS (my review) — owner review pending** | hook on frame 0, payoff of each read inside its line, recap + rule |
| 10 Reusability | **PASS** | `06-reusable-improvements.md`, hub content-intelligence system |

## Known limitations (nothing hidden by a cut)

| Owner t | Player | Defect (motion validator) |
|---|---|---|
| -0.32 | O1 | leg overreach 1 frame (pre-roll, before the hook frame) |
| -0.60 | X4 / X5 | elbow limit at frame 0 of the dump / kick plays (the edit never shows frame 0 of these plays) |
| 2.08 | X5 | pelvis pop 64.8 m/s² (shoot, sinking step) |
| 2.35 | O5 | pelvis pop 106.9 m/s² + overreach, 1 frame, as he slides into the catch (dump) |
| 2.80–3.45 | X3, X4 | leg overreach 1 frame each during late rotations |
| 3.40 | O5 | pelvis pop 93.0 m/s² at the layup landing |

Other honest notes:
- Blender is NOT in the render path (Remotion Tactical3D engine + Motion Engine V4). No new Blender rig or licensed mocap
  was added; the brief's "Blender animation upgrade" was met by the existing V4 engine and the validators, not by Blender.
- No alternative takes of single lines were generated: the single take passed the narrator check and kept credits low.
- The recap uses "STAYS LOW? SHOOT." instead of "STAYS LOW → SHOOT" (the E2A title font has no arrow glyph).
- The loop back to the first frame is not exact (the close ends on the catch, the hook starts on the perimeter swing).
- The entry pass in shot 03 is in slow motion (≈0.35×) to read the pass between X1 and X2; no "slow motion" label.
- Human checks still needed: phone-speaker listen, one full-speed watch by the owner.

## Alternative hook export
`e2a-how-to-beat-23-zone-v1-hookC.mp4` (29.85 s, 1080×1920, 30 fps, AAC 224 kbps): same edit and take, opening "One catch.
Three ways to punish a two-three zone." Every later shot is shifted by exactly 1.055 s. Checks on the final file:
`qc-video.py` (16 LUFS config) **PASS, 0 warnings**, -16.0 LUFS, true peak -1.5 dBTP; `qc-floor-flicker.py` **0 bad frames / 893**,
0 blinks in the 4 frozen spans (`build/qc-C/`). SRT: `e2a-how-to-beat-23-zone-v1-hookC.srt`.

## Publication (owner order 2026-11-29 11:29 UTC)
Master A scheduled in Metricool for IG Reel + TikTok 29 Nov 22:40 Sydney (post 446314903); IG Trial Reel 30 Nov 06:40 Sydney
(post 446315010) with a modified copy (3 % zoom, grade, voice EQ, -14 LUFS, SSIM 0.65; `media/manual/zone-23-breaker-v6-2026-11-29-trial.mp4`).

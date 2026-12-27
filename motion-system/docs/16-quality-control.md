# 16 — Quality control: automatic video QC + catalog gate

## 1. `tools/mds/mds_qc.py` — one command per render
```bash
python3 tools/mds/mds_qc.py out.mp4 --profile tactical --layout layout.json --json qc.json --md qc.md
python3 tools/mds/mds_qc.py renderA.mp4 --compare renderB.mp4                     # determinism: renders must match
python3 tools/mds/mds_qc.py master.mp4 --compare trial.mp4 --expect-different     # trial reel: SSIM < 0.95 (owner rule 3)
```
ffprobe + ffmpeg decode the video once at 120 px wide (uint8) and the audio once as PCM; a 42 s 1080×1920 reel takes ≈ 10 s.
Exit code 2 on FAIL.

| Check id | FAIL / WARN when | Notes |
|---|---|---|
| `format.resolution`, `.fps`, `.pix_fmt`, `.codec` | not the profile aspect (1080×1920 / 1920×1080…), not 30 fps, not yuv420p (yuvj420p = WARN), not h264 (WARN) | `--expect WxH`, `--fps` override |
| `format.duration` | outside the profile `duration_s` (WARN) | |
| `format.audio`, `format.av_sync_length` | no audio (FAIL); audio/video lengths differ > 0.1 s (WARN) | |
| `black` | any black frame run mid-video (FAIL) | ≤ 0.5 s fade at the very start/end tolerated |
| `frozen` | undeclared identical-frame span ≥ 2 s (WARN), > max silence 2.9 s (FAIL) | declare intended freezes in layout `"freezes": [[t0,t1]]`; a still end card ≤ 5 s is reported as `end_hold` (WARN if > 2.9 s) |
| `frozen.stutter` | > 2 isolated duplicate frames inside motion (WARN) | dropped/duplicated render frames |
| `flicker` | ≥ 2 (WARN) / ≥ 6 (FAIL) repeated oscillations: global mean-luma spikes or an 8×8 block blinking again within 15 frames | isolated single oscillations are listed but not counted (fast motion) |
| `artefact.single_frame` | a frame unlike both neighbours while the neighbours match (white/tiled/OOM frame) (FAIL) | |
| `loudness.integrated`, `.true_peak` | outside −14 ±1 LUFS, TP > −1 dBTP (FAIL) | ffmpeg `ebur128=peak=true` |
| `audio.clipping` | runs of ≥ 3 full-scale samples (FAIL) | |
| `audio.silence` | a silent span (< −45 dBFS, 50 ms windows) longer than the profile max silence (FAIL) | |
| `ending.audio`, `ending.video` | audio still loud in the last 50 ms; strong motion on the last frames (WARN) | loop endings legitimately warn on video |
| `colour.shot_drift` | a*b* colour-cast jump > 12 ΔE between consecutive shots (WARN) | lightness changes are reported, not penalised |
| `layout.offscreen`, `.safe_zone`, `.text_over_subject` | text outside the frame / in platform UI zones / over ball, players, rim, faces during the same time (FAIL) | layout boxes with times |
| `layout.reading_time` | text shorter than `0.3 s + words / 3` (min 0.7 s) (WARN) | |
| `layout.animation_speed` | `anim_in/out_frames` < `DUR.micro` (4) or `travel_px / frames` > 51 px/frame (1/3 rule) (WARN) | |
| `compare.frame_count`, `compare.similarity` | frame counts differ; > 2 frames with SSIM < 0.98 (FAIL) in determinism mode; trial mean SSIM ≥ 0.95 (FAIL) | per-frame PSNR/SSIM, identical-frame count, worst frame |

Layout JSON (written by the episode generator or by hand): see the docstring in `mds_qc.py`; same box format as
`mds_art_audit.py`.

### Tests
`tools/mds/tests/test_qc.py` builds synthetic lavfi clips (540×960, 5–6 s): a clean clip (navy field, moving gold box,
1 kHz tone at −14 LUFS with a fade) passes **every** check; each defect clip makes its detector fire: 2 black frames, a
3.3 s freeze (and passes when declared), a blinking block, periodic luma spikes, one white frame, −32 LUFS, clipped PCM,
a 3.5 s silent gap, a hard audio cut, a navy→orange shot change, identical / glitched / trial-graded comparison renders,
yuv444p and a wrong resolution, plus layout defects (title in the top UI band, label off-screen, subtitle over the ball,
9 words shown 0.6 s, a 2-frame 700 px slide).

### Calibration on delivered E2A videos (read-only, `media/manual/`)
- Twirl Action V2 reel: PASS.
- Basketball IQ 02 V2: loudness −16.2 LUFS FAIL (expected: approved −16 era, not re-rendered), yuvj420p WARN.
- Break the Zone from Within: 3.3 s still end card reported as end hold (WARN).
- Zero Cut original: repeated local oscillation at 13.0–13.9 s — a real one-frame camera jitter visible on the frames.

## 2. Other gates
- **Art direction**: `tools/mds/mds_art_audit.py` on stills / sampled frames (doc 14).
- **Catalog**: `python3 tools/mds/mds_catalog.py --check` validates every `motion-system/catalog/*.json` entry against
  `motion-system/catalog/schema.json` (dependency-free subset validator): required fields, id pattern + prefix ↔ module,
  unique ids, `file` exists and `export` is really exported there, profiles exist, status `experimental | candidate`
  (`approved` only with `approved_by_owner {date, message}`), warnings for missing stills / `ms_per_frame` on candidates.
  Without `--check` it also writes `motion-system/CATALOG.md` and `motion-system/catalog/index.json` (run it after the module
  catalogs are merged; the outputs are generated, never edited by hand).
- **Profiles**: `python3 tools/mds/mds_profiles.py --check`.
- Existing repo gates still apply for episodes (CLAUDE.md §5): `qc-tactical3d`, `qc-bounds`, `frame-fit`, `qc-floor-flicker.py`,
  narration validator, script integrity with real STT, sound gate, human listening and phone-size viewing.

## 3. Running all MDS tool tests
```bash
python3 -m pytest -q tools/mds/tests/test_profiles.py tools/mds/tests/test_select.py tools/mds/tests/test_art_audit.py \
                     tools/mds/tests/test_qc.py tools/mds/tests/test_catalog.py
```

## 4. Limits
- Thresholds are tuned on synthetic clips and a handful of delivered reels; expect to adjust after the first real batch.
- 120-px analysis misses flicker in very small regions (< ~1 % of the frame); `scripts/qc-floor-flicker.py` stays the
  reference for frozen floor graphics.
- Silence is measured on the full mix (music counts as sound); voice-gap checks remain in the narration validator.
- Automatic QC is not taste: the owner's viewing and listening are the final gate.

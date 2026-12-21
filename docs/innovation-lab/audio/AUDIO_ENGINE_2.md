# E2A Audio Engine 2 (Innovation Lab S2, team D `audio2`, 21 Dec 2026)

Builds on `tools/lab/audio/audio_qc2.py` + `direct_script.py` (session 1). **0 ElevenLabs calls, 0 credits, nothing published.**
Claude cannot hear: every audio result below is a measurement; human listening is pending for all of them.

## 1. Narration direction: the owner's 5 styles (`narration_styles.py`, `direct_script.py --style`)
- `direction_templates.json` → new `styles` block: `tactical_authority`, `curiosity_suspense`, `documentary_storytelling`,
  `high_energy_social`, `educational_clarity`. Each controls intensity, pace (WPM range), emphasis (CAPS budget), pauses
  (gap targets per punctuation), tension / surprise / mystery / energy (0-5), the emotional shift (turn tag + cue words),
  sentence endings ('!' policy, max questions) and comma-splice handling. Built on one of the 8 session-1 templates.
- Rewrite is punctuation/sentence-length only (never adds content words): long sentences split at `, and/but/so/then`,
  comma splices before a pronoun become two beats (not in documentary), `!` removed in calm styles, one `!` on a short
  high-energy hook, ellipses/[pause] removed.
- **Per-phrase tags vs the owner rules:** `tools/narrator.py` rejects > 2 tags in a continuous take (Audio System V2,
  Triple Impact lesson: each tag restarts the delivery). So the emitted prompt has the opening tag + one turn tag; the
  per-phrase delivery is carried by text and listed per phrase in the sheet. A `prompt_per_phrase_EXPERIMENT` (tag on every
  delivery change) is produced for an A/B only and FAILS narrator.py on purpose. CLAUDE.md rule 1 ("inline tags per phrase")
  and rule 8 ("one continuous take, short tags") pull in different directions: the owner should decide.
- Targets come from data: `take_metrics.py` over 12 raw Nathaniel takes (`take_corpus.json`) → `NARRATION_STYLES_DATA.md`.
  Clear signals: WPM (social/curiosity 177-204, tactical 162-178, educational 153-169, Point Guard 124), median F0
  (high-energy 167-199 Hz vs educational 133-142 Hz), pause share (0.19-0.24 reels vs 0.03 Learn). Weak signals: sentence-end
  pitch (noisy, not used for targets), Scribe pause medians (Scribe word ends absorb gaps). Documentary has no true
  documentary take: its targets are partly extrapolated.
- Demo: `styles_demo/` = 5 directed versions of one 21-word script + `ESTIMATE.md` (characters per prompt; credits only via
  `estimate_only`). All 5 pass `narrator.py params` and `check`.

```
python3 tools/lab/audio/direct_script.py script.txt --style all --out-dir out/
python3 tools/lab/audio/direct_script.py script.txt --style curiosity_suspense --script-json script.json --md sheet.md
python3 tools/lab/audio/take_metrics.py --corpus tools/lab/audio/take_corpus.json --md data.md
```

## 2. Adaptive music (`adaptive_mix.py`)
Duck (phrase-level, 18 dB speech-band target, slow ramps) → lift in pauses >= 0.6 s (<= 4 dB) → accents from an events JSON or
`--auto-events N` (longest sentence gaps; capped at 1.5 dB inside speech) → optional tension build (low-pass 1.2 kHz opening +
gain ramp, smooth 0.5 s entry) → voice guard (no speech frame < 12 dB over music; 60 ms attack, 0.4 s release) → ending on
the final phrase (bar cut with `--bpm`/`--beat0`, else cosine fade; with `--program-s` the music carries the end card to the
program end, never leaving silence) → master -14 LUFS fixed gain + TP limiter only if needed (iterated to +-0.3 LU).
`--bpm auto` (onset autocorrelation) is an EXPERIMENT: confidence was 0.06-0.10 on both demo beds, so it fell back to a fade.

| Demo (measured) | A delivered: margin median / windows < 12 dB / LUFS | B adaptive |
|---|---|---|
| Point Guard V001 (raw ElevenLabs bed, trim -19.3 dB) | 12.9 dB / 38 of 90 / -14.2 | 19.9 dB / 4 of 90 / -14.2, TP -1.5 |
| Hidden Layup V4 (bed +6 dB, tension 8-12 s, 3 auto accents) | 27.0 dB (music maybe inaudible) / 0 / -16.0 (approved -16 era) | 21.7 dB / 2 of 36 / -14.3, TP -1.5 |

Hidden Layup A is estimated from the mono mix minus the processed voice (voice share 0.99).

## 3. Audio QC detectors (`audio_detectors.py`, qc2 `--audio-detect`)
CUT_NARRATION, ABRUPT_END, LONG_SILENCE, CLIPPING, DISTORTION, MUSIC_LOUD, LEVEL_JUMP (on the bed, not the mix), AV_DESYNC
(phrase onsets vs words JSON, bias -30 ms calibrated on 12 takes), TOO_FAST (WPM), DURATION. Class per finding: AUTO
(FAIL/WARN/PASS) or HUMAN-LISTEN-PENDING. In qc2 (opt-in flag, nothing else changes): AUTO FAIL = ERROR, AUTO WARN =
HEURISTIC, HUMAN-LISTEN = HUMAN. Tests: `tools/tests/test_lab_audio_detectors.py` (28 synthetic positive/negative tests).
Known: Scribe words read 40-120 ms late (AV_DESYNC WARN on E2A Learn takes); `edit-words.json` of Point Guard V002 is
an edit timeline, so it correctly FAILS against the raw take.

## 5. Real styles takes (wave 5, `audio5`) — see `styles_demo/STYLES_REPORT.md`
- `script_align.py`: known-script energy alignment (0 credits) when TTS/Scribe words were not saved; labelled
  `energy_dp_estimate` (NOT TTS, NOT STT). `--validate` vs real TTS alignment: median start error 50-100 ms on 8 takes.
- `style_compare.py`: take_metrics + emphasis word + per-sentence contour + style targets + pairwise JND check.
- `styles_pack.py process|mix|pack|all`: voice-dynamics --preserve -> -14 LUFS, detectors + narration validator; adaptive
  music demo (library drop on the reveal, 1 SFX event, audio gate); comparison MP3 + 1080x1920 drawtext MP4.
- Corpus: 5 `styles21_*` takes added as `real: true, synthetic: false, use_for_targets: false` (listed, not used for targets).
- Tests: `tools/tests/test_lab_audio_styles.py`.

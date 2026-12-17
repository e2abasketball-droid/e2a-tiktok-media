# E2A AUDIO SYSTEM V2 + VISUAL SYSTEM V2 — reusable components (Triple Impact V2)

All components are opt-in: old episodes render exactly as before.

## Audio
| Component | File | Use |
|---|---|---|
| Continuous prompt | `tools/narrator.py` (`flow: "continuous"` is the default) | `python3 tools/narrator.py params script.json` → one paragraph, first tag only, max 2 tags, max 12 words per tag, no `[pause]`, no `...`, no line breaks. `"flow": "lines"` = legacy. |
| Continuous Narration Validator | `tools/e2a_narration_validator.py` | `--audio X --words W --stage raw\|processed` classifies every word gap by MEASURED silence (< speech median −30 dB): NATURAL (sentence end ≤ 0.75 s / comma ≤ 0.35 s), LONG, INTERRUPT (inside a phrase > 0.18 s, +0.05 s before p/b/t/d/k/g), DIGITAL_SILENCE (< −70 dB inside a phrase). `--stage render --mix MIX --render MASTER` = master vs mix (lag, gain, residual SNR overall + per word; PASS > 20 dB and worst word > 12 dB). `--candidates "1.85-2.05,..."` maps suspicious windows. Always writes `perceptual_listening: PENDING (human)`. |
| Waveform compare | `tools/e2a_waveform_compare.py` | before/after PNG with silences ≥ 0.35 s in red. |
| Gentle ducking | `template/audio-mix.json` | duckDb 4, duckBassDb 3, pauseMinSec 1.0 (was 8 / 6 / 0.45). |
| Audio-first fit | `tactical/episodes/ti/v2/_voice-tiv2.py` | uses the take as is (lead 0.25 s, tail 2.8 s), never inserts silence; snaps phrase onsets to the measured attack. |

## Visual (`template/src/t3d/zonev2.tsx`, world overlays `ov3`)
| Type | Props | Notes |
|---|---|---|
| `respCells` | `ids, from, to, play-time, opacity (0.22), stagger, focus: [[age, ids, dimOthers]], merge: {ids, at, out, color}` | Individual Responsibility Map V2: per-defender ellipse (rx 2.3, ry 2.0) clipped by bisectors with team-mates (gap 0.45) and court bounds, Chaikin-smoothed, recomputed every frame. `merge` = Defensive Coverage Merge V2 (smoothed hull of a group). Illustrative surfaces, never percentages. |
| `driveWindow` | `src, target, on, off, halfAngle, maxLen, color` | Dynamic Space Compression V2: wedge length = real free distance to the first defender inside the cone (minus body 0.45 m). Fades when the lane closes. Never a probability. |

Screen items (`template/src/t3d/tripleimpact.tsx`): `choice` options accept `mini: '2-3'|'3-2'` (SVG mini-court, basket up) and `compact: true` (250 px cards).

Python helpers (`tactical/episodes/ti/v2/v2_lib.py`):
- `mcam(name, plays_times, ids, c1, c2, c3, pick, safe, aspect)`: **Mobile-First Tactical Camera**. Fits the three candidates (C1 V1 diagonal, C2 elevated/closer, C3 near-overhead), records player px and floor px/m into `CAMERA_REPORT`, returns the chosen one. `aspect` for split panels (1080/960).
- `count_ov(z, play, ts, ...)`: **Formation Counting V2**, gold chain + rings on exactly the group of 2, then the group of 3; big numbers placed by `place_label` (8 directions × 3 radii, scored against players, rim and previous labels).
- `cells`, `drive_win`, `shot_space`, `pass_win`, `corner_zone`, `droute` (rotation trail), `ring`, `threat`, `sub_groups`, `widx`.

## Rules learned (now in the standards)
1. One continuous paragraph per take; short tags; never insert silence to reach a length. If the take is short, the edit adapts or the script grows.
2. Validate three stages before delivery: raw take, processed voice, master vs mix.
3. Formation and comparison shots: basket at the top, same camera for 2-3 and 3-2.
4. Measure player size against the V1 framing; target +15–25 % or more on phones.
5. A tactical surface is illustrative: never label it with a percentage or a probability.

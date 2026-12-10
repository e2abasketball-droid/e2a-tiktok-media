# 05 — Reusable pipeline improvements

| System | Where | Reuse for |
|---|---|---|
| Causal validator with gates (screen before reaction, pin before commit, helper home until the trigger, no early cut, receiver behind the helper, lane OPEN by reach envelope) and truth windows | `tools/bsdive23_validate.py` (+ `tools/court_geometry.py`) | any zone attack: copy the CAUSAL section, rename helper / cutter / passer |
| Truth-window gating in the edit (`gate()`): every pin, space and ghost is shown only where the simulation says it is true; generator fails otherwise | `tactical/episodes/_gen-bsdive23.py` | 2-3, 3-2, 1-3-1, 2-1-2, high-post edits |
| Teaching ghost from an alternative play (`ghostBody` + `fromPlay`): the WRONG timing drawn as a translucent body next to the real possession | spec writes `tactical/plays/bsdive23-early.json`; shot 10 | "too early / too late" lessons (cuts, closeouts, rotations) |
| Long SET pre-roll (7.5 s) so the hook plays on the real formation, no reset | spec `PRE` | every hook that must show the defense first |
| CauseEffect (lock ring, ghost at the origin, red trail) + measured space point | `_e2a_cause_effect.py` | helper rotations |
| Fixed-camera diagnostics A–H (full possession 1.0x, per-relationship, graphics tracking) | `bsdive23/_diag-bsdive23.py`, `_render-diag.sh` | animation QA before any edit |
| Body-only reuse for the trial: render only the trial hook, splice the main body frames (body timings identical by construction) | `bsdive23/_render-trial.sh` | every trial Reel with a different hook: ~85 % less render time |
| Music fit speed fix (cumulative-sum moving mean) and track extension by self-crossfade | `scripts/tactical-music-bed.py` | every music bed |
| Cover from the real frozen trigger frame (same engine, same truth) | `_gen-bsdive23.py --cover` | every IQ cover |
| CTA burnt in after render, audio untouched | `tools/apply_content_cta.py` | all reels |

Subtitles: one sentence per block, keywords gold (`keywords`), y 1500. Narration: one take holding body + alt hooks, cut by `_voice-*.py`. CTA config: `config/content-services-cta.json` (+ `--set` overrides).

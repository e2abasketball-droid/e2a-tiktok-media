# 07 · Reusable system (for the next Basketball IQ episode)

| Module | File | What it gives you |
|---|---|---|
| Play spec with truth windows | `template/tactical/specs/_gen-zone32iq.py` | Owner-coordinate tracks, ball events, causes per defender, v33 extras. Copy it and change the tracks. |
| Simulation validator | `tools/zone32iq_validate.py` | Reads 120 fps frame dumps and checks shape, spacing, speed and acceleration, pass openness (reach envelope), and a helper chosen by the simulation. It also checks the timing of the lane opening, the cutter's advantage, frozen defenders and the cause audit, then emits events, advantage and truth windows. |
| Truth-window graphics | `template/tactical/episodes/_gen-zone32iq.py` | Graphics appear only while the validator says the thing is true (`help_commit`, `lane_open`…). This prevents labels that lie. |
| Voice placement | `_voice-zone32iq.py` | Places each line at an anchor time, splits at silences, and builds both M and S versions from one take. |
| Diagnostics | `_diag-zone32iq.py` + `_render-diag.sh` | The five named diagnostics with a label stamp. They render sequentially. |
| Render chain | `_render-episode.sh` | Renders M, then S, then muxes the audio, sequentially. Never in parallel. |
| Speed guard | `check_speed` in the episode generator | Fails if any remap segment is faster than 1.05x. |

## Engine lessons from this episode
- A cutter starting from a stand needs a gradual ramp with intermediate knots (for example 0.6 → 1.4 → 2.4 m/s). With a steep start, V4 leaves a foot planted and the pelvis drops to the floor.
- `fit-search.mts` only reads yaws passed as a separate argument (`--yaws -40,-30`). The `=` form is silently ignored.
- The FACE "path" action crashes test-play (posAt undefined). Avoid it during moves.
- `voice-dynamics.py --preserve`: its limiter at 0.84 costs about 1.2 LU, so mixes land about 1 LU below the target.

# Reusable improvements (V2) — all opt-in, defaults unchanged

## Audio system
| Component | Where | What |
|---|---|---|
| Continuous Narration Generation | `episodes/z23/v2/_voice-z23v2.py` (pattern) | whole script in ONE generation, used as one file; only pre-roll trim and floor padding |
| Natural Sentence Grouping | `SCRIPT_V2.md` rules | one paragraph, short tags, commas inside one explanation |
| Precise word timings | ElevenLabs Scribe on the exact take | replaces TTS alignment (V1 alignment was 0.1-0.3 s off and caused a cut inside a word) |
| Micro Silence Detection / Audio Gap Validation | `scripts/audio-gap-audit.py` | 10 ms RMS; classes A breath, B grammatical, C consonant, D artificial, E digital silence, F sync; `--check` intervals; LUFS/TP/clipping/gain jumps; detects only, never edits |
| Continuous Music Bed | `music/e2a_music.py` + `E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}'` | no strategic music drop-out |
| Voice polish + Final Audio QC | `episodes/z23/v2/_audio-z23v2.sh` | HPF, EQ, de-esser, 2.6:1 soft-knee compression, fixed gain to -14 LUFS, TP limiter -1.5 dBFS; mobile simulation 300-7k mono |
| Subtitle plate | `ep.subtitlePlate` (screen3d PremiumSubtitles) | navy plate behind each sense unit |

## Visual system (`src/t3d/zonelinks3d.tsx`)
| Overlay | Use |
|---|---|
| `zoneLinks` + `hull` | Connected Defensive Structure V2 + ball-side compression (hull of the real defender positions every frame) |
| `prevMarks` | Previous Position Tracking: rings at the positions before the pass + short progressive arrows |
| `activeRing` | Active Defender / Responsibility Transfer (one ring, crossfade on the catch) |
| `groupBand` | 2 UP TOP / 3 BEHIND grouping bands |
| `protect` | Interior protection: middle disc (centroid of the defenders) + rim ring |
| `ballTrack` | Passing Ball Tracker: ring under the real ball + dashed trail behind it only |
| `courtLook.paint` | defender/paint separation (translucent navy) |
| `play.turnStepsAccel` (library33) | capped hip turn during the first steps of a move (twist frames halved) |
| Camera test A/B/C | `_gen-z23-reel-v2.py --cam A|B|C` |

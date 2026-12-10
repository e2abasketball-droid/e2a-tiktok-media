# How to beat the 2-3 zone · V6.0 "The 2-3 Zone Breaker" (2026-11-28)

Final: `e2a-how-to-beat-23-zone-v1-master.mp4` (28.8 s) + alternative hook `e2a-how-to-beat-23-zone-v1-hookC.mp4` (29.8 s),
not in git, delivered in the project folder `tactical-studio/zone-23-breaker-v6/`. Master A published by owner order on 2026-11-29 (Metricool 446314903 IG+TikTok, trial 446315010); hook C QC PASS (`docs/05-qa-report.md`).

| Brief deliverable | Where |
|---|---|
| 1 Reference audit | `docs/01-reference-audit.md` |
| 2–6 Historical analysis, top / under-performers, insights, content intelligence | Knowledge Hub `docs/content-intelligence/` (branch `claude/project-thread-5436df`) |
| 7–8 Three scripts + final script | `docs/02-scripts.md`, `script.json` |
| 9–10 Canonical 5v5 play + three branches | `tactical/specs/_gen-zone23-v6.py` → `tactical/zone23v6/e2a_zone23_v6.json`, `tactical/plays/zone23v6-*.json`; `docs/03-play-definition.md` |
| 11 Fixed-camera diagnostic | `diag/` props; video `zone23v6-diagnostic-fixed-camera.mp4` in the delivery folder |
| 12 Character animation | Motion Engine V4 opt-ins in the plays; motion validator reports `validation/motion-validation-*.md` (no Blender in the render path) |
| 13 Storyboard | `docs/04-storyboard.md` |
| 14, 16, 17 3D scenes, motion graphics, Remotion composition | `Tactical3DV2` with `build/props-{A,C}.json` from `tactical/episodes/_gen-zone23-v6.py`; new `2-3m` coverage scheme in `src/t3d/coverage3d.tsx` |
| 15 Narration | take `public/zone23v6/nathaniel-zone23v6-take-raw.mp3`, edit `_voice-zone23v6.py`, mixes `public/zone23v6/mix-{A,C}.wav` |
| 18 Subtitles | `build/e2a-how-to-beat-23-zone-v1-{A,C}.srt` |
| 19–20 Master + alternative hook | delivery folder |
| 21 QA report | `docs/05-qa-report.md`, `validation/`, `build/qc-*` |
| 22 Reusable improvements | `docs/06-reusable-improvements.md` |
| Film Room metadata | `docs/07-film-room-metadata.json` |

## Rebuild

```
python3 tactical/specs/_gen-zone23-v6.py
python3 ../tools/zone23v6_validate.py            # see the header for the exact flags
python3 tactical/episodes/zone23v6/_voice-zone23v6.py
python3 scripts/voice-dynamics.py --voice public/zone23v6/voice-A.wav --words tactical/episodes/zone23v6/zone23v6-A.words.json \
   --curve tactical/episodes/zone23v6/voice-dynamics-A.json --out public/zone23v6/voice-A.proc.wav --preserve --mix-lufs -16 \
   --music public/zone23v6/music-A.mp3 --mix-out public/zone23v6/mix-A.wav --duration 28.792
python3 tactical/episodes/_gen-zone23-v6.py --hook A --out props.json --fit ep.json
npx remotion render src/index.ts Tactical3DV2 out.mp4 --props=props.json --muted --gl=swangle --concurrency=2 --timeout=180000 --crf=16
# then mux public/zone23v6/mix-A.wav (AAC 224k). Hook C: same with C / 29.847 s.
```

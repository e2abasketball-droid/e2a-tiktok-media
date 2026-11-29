# The Hidden Layup V3 (BLOB box, screen the screener)

Owner brief 2026-11-28 23:55 UTC, "Ultimate tactical clarity & cinematic rebuild". V2 files are untouched.
NOT published.

## Files

| File | What |
|---|---|
| `../../specs/_gen-hidden-layup-v3.py` | play generator: `tactical/plays/hidden-layup-v3.json`, `tactical/hidden-layup/e2a_hidden_layup_v3.json` |
| `../_gen-hidden-layup-v3.py` | edit generator (shots, cameras, gated graphics) |
| `_voice-hidden-layup-v3.py` | fits the one Nathaniel take (silences only) |
| `script.json` | three hooks, lines and tags |
| `validation/` | play validator, screen advantage report + config, motion, flicker, qc-video |
| `docs/01..05` | V2 critique and coverage, advantage validation, storyboard, QA, reusable components and changelog |
| `props-master.json` | props used for the master render |
| `e2a-hidden-layup-blob-v3.srt` | subtitles |

## Rebuild

```
cd template
python3 tactical/specs/_gen-hidden-layup-v3.py
node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/hidden-layup-v3.json frames.json 120
python3 ../tools/hidden_layup_validate.py --canonical tactical/hidden-layup/e2a_hidden_layup_v3.json \
  --play tactical/plays/hidden-layup-v3.json --frames frames.json --out val.json --md val.md
python3 ../tools/screen_advantage.py --frames frames.json \
  --config tactical/episodes/hidden-layup-v3/validation/hidden-layup-v3-advantage-config.json --out adv.json --md
python3 tactical/episodes/hidden-layup-v3/_voice-hidden-layup-v3.py
python3 ../tools/narrator.py process --voice public/hidden-layup-v3/voice.wav \
  --words tactical/episodes/hidden-layup-v3/hidden-layup-v3.words.json \
  --curve tactical/episodes/hidden-layup-v3/voice-dynamics.json --out public/hidden-layup-v3/voice.mix.wav \
  --music public/hidden-layup-v3/music.mp3 --mix-out public/hidden-layup-v3/mix.wav --duration 29.34 --run
python3 tactical/episodes/_gen-hidden-layup-v3.py --out props.json
npx remotion render <bundle> Tactical3DV2 v3.mp4 --props=props.json --muted --concurrency=3 --crf=16
ffmpeg -i v3.mp4 -i public/hidden-layup-v3/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest master.mp4
```

Diagnostics: `python3 tools/motion/diag_episode.py --play tactical/plays/hidden-layup-v3.json --cam blob|blobscreen2|blobpass ...`
(run from the repo root). Do not render several Remotion jobs in parallel: memory pressure produced white (lost
WebGL context) frames once.

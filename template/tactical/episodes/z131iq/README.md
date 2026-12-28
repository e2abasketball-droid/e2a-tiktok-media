# E2A Basketball IQ · How to beat a 1-3-1 zone (V1, 2026-11-29/30)

"One defender. Two threats. Make him choose." Not published.

| Deliverable | Where |
|---|---|
| Master 35.25 s | `build/e2a-how-to-beat-131-zone-v1-master.mp4` (+ `.srt`) |
| Short 25.99 s | `build/e2a-how-to-beat-131-zone-v1-short.mp4` (+ `.srt`) |
| Diagnostics | `diag/diag-A.mp4` (full possession), `diag-B.mp4` (corner read), `diag-C.mp4` (interior read) |
| Cover | `build/e2a-how-to-beat-131-zone-v1-cover.png` |
| Docs | `docs/01`-`08` (audit, script + hooks, play, storyboard, QA, modules, no-audio test, scorecard) |
| Validation | `validation/` |

MP4/PNG/WAV are not committed (delivery copy in the project files folder `tactical-studio/zone-131-iq/`).

## Rebuild
```
python3 tactical/specs/_gen-z131iq.py
for b in corner inside; do node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/z131iq-$b.json <dir>/z131iq-$b.frames.json 120; done
python3 ../tools/z131iq_validate.py --canonical tactical/z131iq/e2a_z131iq.json --plays tactical/plays --frames <dir> \
   --out tactical/episodes/z131iq/validation/z131iq-tactical-validation.json --md ...md
python3 tactical/episodes/z131iq/_voice-z131iq.py                       # take is never regenerated
python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-10.mp3 ...   # see music-report-{M,S}.json
python3 scripts/voice-dynamics.py --voice public/z131iq/voice-M.wav --words tactical/episodes/z131iq/z131iq-M.words.json \
   --curve tactical/episodes/z131iq/voice-dynamics-M.json --out public/z131iq/voice-M.proc.wav --preserve --mix-lufs -13.8 \
   --music public/z131iq/music-M.mp3 --mix-out public/z131iq/mix-M.wav --duration 35.25      # S: 25.985
python3 tactical/episodes/_gen-z131iq.py --mode M --out props-M.json --fit fit-M.json          # S: --mode S
npx remotion render src/index.ts Tactical3DV2 render-M.mp4 --props=props-M.json --muted --gl=swangle --concurrency=2 --timeout=240000 --crf=16
# mux public/z131iq/mix-M.wav (AAC 224k). Diagnostics: python3 tactical/episodes/z131iq/_diag-z131iq.py, render diag/diag-{A,B,C}.json (crf 20)
```

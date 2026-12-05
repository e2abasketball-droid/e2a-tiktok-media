#!/bin/bash
# OFF-BALL SCREEN TO SEAL audio (from template/): voice fit from the ONE take, original E2A bed hiphop_b (music/e2a_music.py,
# synthesised, no samples, --no-sfx: no squeak, no swish, no bounce), voice-dynamics --preserve at -14 LUFS, TP guard.
set -e
python3 tactical/episodes/offball-seal/_voice-offball.py
python3 tactical/episodes/_gen-offball-seal.py --words tactical/episodes/offball-seal/offball.words.json --voice offball-seal/voice.wav --out /tmp/obs/props-v.json > /tmp/obs/meta-v.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/obs/meta-v.json'))['duration'])")
python3 ../music/e2a_music.py --words tactical/episodes/offball-seal/offball.words.json --story tactical --track hiphop_b --out public/offball-seal/music.mp3 \
  --duration $DUR --drop-at 60.4 --payoff-at 128.7 --history "" --voice public/offball-seal/voice.wav --no-sfx --soft-edges --mix-json /tmp/obs/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/offball-seal/voice.wav --words tactical/episodes/offball-seal/offball.words.json \
  --curve tactical/episodes/offball-seal/curve.json --out public/offball-seal/voice.mix.wav --preserve --music-gain 6.4 \
  --music public/offball-seal/music.mp3 --mix-out public/offball-seal/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/offball-seal/voice-dynamics.json
ffmpeg -v error -y -i public/offball-seal/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/offball-seal/mix.final.wav
# clean master without VO: same bed, same gain staging as in the mix
ffmpeg -v error -y -i public/offball-seal/music.mp3 -af volume=6.4dB -t $DUR -ar 48000 -c:a pcm_s24le public/offball-seal/music-only.wav
echo "AUDIO $DUR"

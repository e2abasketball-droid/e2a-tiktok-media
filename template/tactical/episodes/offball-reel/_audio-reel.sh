#!/bin/bash
# ONE SCREEN. TWO READS. audio (from template/): voice fit from the ONE take, original E2A bed drive_b (music/e2a_music.py,
# synthesised, --no-sfx: no squeak, swish or bounce), drop on OPTION 1, payoff on OPTION 2; voice-dynamics --preserve -14 LUFS.
set -e
python3 tactical/episodes/offball-reel/_voice-reel.py
python3 tactical/episodes/_gen-offball-reel.py --words tactical/episodes/offball-reel/reel.words.json --voice offball-reel/voice.wav --out /tmp/obs/reel-props-v.json > /tmp/obs/reel-meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/obs/reel-meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(json.load(open('/tmp/obs/reel-meta.json'))['cuts']['opt1']+0.2)")
PAY=$(python3 -c "import json;print(json.load(open('/tmp/obs/reel-meta.json'))['cuts']['opt2']+0.45)")
python3 ../music/e2a_music.py --words tactical/episodes/offball-reel/reel.words.json --story tactical --track drive_b --out public/offball-reel/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/offball-reel/voice.wav --no-sfx --soft-edges > /dev/null
python3 scripts/voice-dynamics.py --voice public/offball-reel/voice.wav --words tactical/episodes/offball-reel/reel.words.json \
  --curve tactical/episodes/offball-reel/curve.json --out public/offball-reel/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music public/offball-reel/music.mp3 --mix-out public/offball-reel/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/offball-reel/voice-dynamics.json
ffmpeg -v error -y -i public/offball-reel/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/offball-reel/mix.final.wav
ffmpeg -v error -y -i public/offball-reel/music.mp3 -af volume=${MUSIC_GAIN:-6.4}dB -t $DUR -ar 48000 -c:a pcm_s24le public/offball-reel/music-only.wav
echo "AUDIO $DUR"

#!/bin/bash
# HOW THE 2-3 ZONE REALLY WORKS audio (from template/): voice fit from the ONE take, original E2A bed (music/e2a_music.py,
# synthesised, --no-sfx: no squeak, swish or bounce; --soft-edges: no first-frame impact, no final hit stack), drop on the
# fast-reversal payoff, second lift on "Five defenders"; voice-dynamics --preserve -14 LUFS, true-peak limiter.
set -e
mkdir -p /tmp/z23
python3 tactical/episodes/z23/_voice-z23.py
python3 tactical/episodes/_gen-z23-reel.py --words tactical/episodes/z23/z23.words.json --voice z23/voice.wav --out /tmp/z23/props-v.json > /tmp/z23/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/z23/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(round(json.load(open('/tmp/z23/meta.json'))['cuts']['pay']+0.1,2))")
PAY=$(python3 -c "import json;w=json.load(open('tactical/episodes/z23/z23.words.json'));print([x['start'] for x in w if x['text']=='Five'][0])")
python3 ../music/e2a_music.py --words tactical/episodes/z23/z23.words.json --story tactical --track ${TRACK:-drive_a} --out public/z23/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/z23/voice.wav --no-sfx --soft-edges > /dev/null
python3 scripts/voice-dynamics.py --voice public/z23/voice.wav --words tactical/episodes/z23/z23.words.json \
  --curve tactical/episodes/z23/curve.json --out public/z23/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music public/z23/music.mp3 --mix-out public/z23/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/z23/voice-dynamics.json
ffmpeg -v error -y -i public/z23/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/z23/mix.final.wav
echo "AUDIO $DUR"

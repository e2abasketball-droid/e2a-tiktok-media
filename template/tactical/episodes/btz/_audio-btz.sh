#!/bin/bash
# BREAK THE ZONE FROM WITHIN audio (from template/): voice fit from the ONE take, original E2A bed (music/e2a_music.py,
# synthesised, --no-sfx: no squeak, swish or bounce; hit on the first frame under STOP), drop on the inside pass (shot a3),
# payoff on the bounce pass to O4; voice-dynamics --preserve -14 LUFS, true-peak limiter.
set -e
python3 tactical/episodes/btz/_voice-btz.py
python3 tactical/episodes/_gen-btz-reel.py --words tactical/episodes/btz/btz.words.json --voice btz/voice.wav --out /tmp/btz/props-v.json > /tmp/btz/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/btz/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(json.load(open('/tmp/btz/meta.json'))['cuts']['a3']+0.25)")
PAY=$(python3 -c "import json;m=json.load(open('/tmp/btz/meta.json'));print(m['cuts']['a4']+3.0)")
python3 ../music/e2a_music.py --words tactical/episodes/btz/btz.words.json --story tactical --track ${TRACK:-drive_a} --out public/btz/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/btz/voice.wav --no-sfx > /dev/null
python3 scripts/voice-dynamics.py --voice public/btz/voice.wav --words tactical/episodes/btz/btz.words.json \
  --curve tactical/episodes/btz/curve.json --out public/btz/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music public/btz/music.mp3 --mix-out public/btz/mix.wav --mix-lufs -14 --duration $DUR \
  --report tactical/episodes/btz/voice-dynamics.json
ffmpeg -v error -y -i public/btz/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/btz/mix.final.wav
ffmpeg -v error -y -i public/btz/music.mp3 -af volume=${MUSIC_GAIN:-6.4}dB -t $DUR -ar 48000 -c:a pcm_s24le public/btz/music-only.wav
echo "AUDIO $DUR"

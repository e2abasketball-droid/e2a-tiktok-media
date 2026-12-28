#!/bin/bash
# TRIAL variant audio (from template/): SAME fitted voice.wav from the ONE Nathaniel take (no regeneration),
# different original E2A bed trap_b (music/e2a_music.py --no-sfx: no squeak, swish or bounce); -14 LUFS --preserve.
set -e
T=tactical/episodes/offball-reel; P=public/offball-reel/trial; mkdir -p $P
python3 tactical/episodes/_gen-offball-reel-trial.py --words $T/reel.words.json --voice offball-reel/voice.wav --out /tmp/trial/props-v.json > /tmp/trial/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/trial/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(json.load(open('/tmp/trial/meta.json'))['cuts']['opt1']+0.2)")
PAY=$(python3 -c "import json;print(json.load(open('/tmp/trial/meta.json'))['cuts']['opt2']+0.45)")
python3 ../music/e2a_music.py --words $T/reel.words.json --story tactical --track trap_b --out $P/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/offball-reel/voice.wav --no-sfx --soft-edges > /dev/null
python3 scripts/voice-dynamics.py --voice public/offball-reel/voice.wav --words $T/reel.words.json \
  --curve $T/curve.json --out $P/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music $P/music.mp3 --mix-out $P/mix.wav --mix-lufs -14 --duration $DUR --report $T/trial/voice-dynamics.json
ffmpeg -v error -y -i $P/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO $DUR"

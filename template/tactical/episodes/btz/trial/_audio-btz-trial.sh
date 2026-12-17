#!/bin/bash
# TRIAL variant audio (from template/): SAME fitted voice.wav from the ONE Nathaniel take (no regeneration),
# different original E2A bed trap_b (music/e2a_music.py --no-sfx: no squeak, swish or bounce); -14 LUFS --preserve.
set -e
T=tactical/episodes/btz; P=public/btz/trial; mkdir -p $P /tmp/btzt
python3 tactical/episodes/_gen-btz-reel-trial.py --words $T/btz.words.json --voice btz/voice.wav --out /tmp/btzt/props0.json > /tmp/btzt/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/btzt/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(json.load(open('/tmp/btzt/meta.json'))['cuts']['a3']+0.25)")
PAY=$(python3 -c "import json;m=json.load(open('/tmp/btzt/meta.json'));print(m['cuts']['a4']+3.0)")
python3 ../music/e2a_music.py --words $T/btz.words.json --story tactical --track ${TRACK:-trap_b} --out $P/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/btz/voice.wav --no-sfx --soft-edges > /dev/null
python3 scripts/voice-dynamics.py --voice public/btz/voice.wav --words $T/btz.words.json \
  --curve $T/curve.json --out $P/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music $P/music.mp3 --mix-out $P/mix.wav --mix-lufs -14 --duration $DUR --report $T/trial/voice-dynamics.json
ffmpeg -v error -y -i $P/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO $DUR"

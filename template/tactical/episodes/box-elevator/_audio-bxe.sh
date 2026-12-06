#!/bin/bash
# BOX ELEVATOR, TWO OPTIONS audio (from template/): voice fit from the ONE Nathaniel take, original E2A bed (music/e2a_music.py,
# synthesised, --no-sfx: no squeak, swish or bounce), drop on "the doors CLOSE", payoff on "ATTACK the rim";
# voice-dynamics --preserve -14 LUFS, true-peak limiter (no bus compression).
set -e
E=tactical/episodes/box-elevator
mkdir -p /tmp/bxe
python3 $E/_voice-bxe.py
python3 tactical/episodes/_gen-box-elevator-reel.py --words $E/bxe.words.json --voice box-elevator/voice.wav --out /tmp/bxe/props-v.json > /tmp/bxe/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/bxe/meta.json'))['duration'])")
read DROP PAY < <(python3 -c "
import json;w=json.load(open('$E/bxe.words.json'))
c=[x['start'] for x in w if x['text']=='close'][0]; a=[x['start'] for x in w if x['text']=='attack'][0]
print(round(c,3), round(a,3))")
python3 ../music/e2a_music.py --words $E/bxe.words.json --story tactical --track ${TRACK:-trap_a} --out public/box-elevator/music.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/box-elevator/voice.wav --no-sfx > /dev/null
python3 scripts/voice-dynamics.py --voice public/box-elevator/voice.wav --words $E/bxe.words.json \
  --curve $E/curve.json --out public/box-elevator/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music public/box-elevator/music.mp3 --mix-out public/box-elevator/mix.wav --mix-lufs -14 --duration $DUR \
  --report $E/voice-dynamics.json
ffmpeg -v error -y -i public/box-elevator/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/box-elevator/mix.final.wav
echo "AUDIO $DUR drop $DROP payoff $PAY"

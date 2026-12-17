#!/bin/bash
# BOX ELEVATOR V3 audio. Same chain as V2 (_audio-bxe2.sh) with the ZERO-credit V3 voice re-cut (_voice-bxe3.py):
# original E2A bed (music/e2a_music.py, --no-sfx: no squeak, swish or bounce), drop on "close the gap", payoff on "four SLIPS",
# NO music before the first word (bed muted until the voice starts, 0.35 s fade in), voice-dynamics --preserve -14 LUFS,
# true-peak limiter (no bus compression).
set -e
E=tactical/episodes/box-elevator-v3
P=public/box-elevator-v3
mkdir -p /tmp/bx3
python3 $E/_voice-bxe3.py
python3 tactical/episodes/_gen-box-elevator-v3-reel.py --words $E/bxe3.words.json --voice box-elevator-v3/voice.wav --out /tmp/bx3/props-v.json > /tmp/bx3/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/bx3/meta.json'))['duration'])")
read DROP PAY V0 < <(python3 -c "
import json;w=json.load(open('$E/bxe3.words.json'))
c=[x['start'] for x in w if x['text']=='close'][0]; a=[x['start'] for x in w if x['text']=='slips'][0]
print(round(c,3), round(a,3), round(w[0]['start'],3))")
python3 ../music/e2a_music.py --words $E/bxe3.words.json --story tactical --track ${TRACK:-trap_a} --out /tmp/bx3/music-raw.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $P/voice.wav --no-sfx > /dev/null
ffmpeg -v error -y -i /tmp/bx3/music-raw.mp3 -af "volume=enable='lt(t,$V0)':volume=0,afade=t=in:st=$V0:d=0.35" -b:a 256k $P/music.mp3
python3 scripts/voice-dynamics.py --voice $P/voice.wav --words $E/bxe3.words.json \
  --curve $E/curve.json --out $P/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music $P/music.mp3 --mix-out $P/mix.wav --mix-lufs -14 --duration $DUR \
  --report $E/voice-dynamics.json
ffmpeg -v error -y -i $P/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO $DUR drop $DROP payoff $PAY voice0 $V0"

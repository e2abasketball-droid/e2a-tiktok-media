#!/bin/bash
# BLIND PIG REF V01 audio: zero-credit re-timed Nathaniel take (_voice-bpr.py), original E2A bed (music/e2a_music.py --no-sfx:
# no squeak, swish or BOUNCE), drop on "Now watch the cutter", payoff on "Wide open", bed muted before the first word,
# voice-dynamics --preserve -14 LUFS, true-peak limiter (no bus compression).
set -e
E=tactical/episodes/blind-pig-ref
P=public/tactical/blindpigref
mkdir -p /tmp/bpr
python3 $E/_voice-bpr.py
python3 tactical/episodes/_gen-blind-pig-ref-reel.py --words $E/blindpigref.words.json --voice tactical/blindpigref/voice.wav --out /tmp/bpr/props-v.json > /tmp/bpr/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/bpr/meta.json'))['duration'])")
read DROP PAY V0 < <(python3 -c "
import json;w=json.load(open('$E/blindpigref.words.json'))
c=[x['start'] for x in w if x['text']=='Now'][0]; a=[x['start'] for x in w if x['text']=='Wide'][0]
print(round(c,3), round(a,3), round(w[0]['start'],3))")
python3 ../music/e2a_music.py --words $E/blindpigref.words.json --story tactical ${TRACK:+--track $TRACK} --out /tmp/bpr/music-raw.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $P/voice.wav --no-sfx > /tmp/bpr/music.log
ffmpeg -v error -y -i /tmp/bpr/music-raw.mp3 -af "volume=enable='lt(t,$V0)':volume=0,afade=t=in:st=$V0:d=0.2" -b:a 256k $P/music.mp3
python3 scripts/voice-dynamics.py --voice $P/voice.wav --words $E/blindpigref.words.json --curve $E/curve.json \
  --out $P/voice.mix.wav --preserve --music-gain ${MUSIC_GAIN:-6.4} \
  --music $P/music.mp3 --mix-out $P/mix.wav --mix-lufs -14 --duration $DUR \
  --report $E/voice-dynamics.json
ffmpeg -v error -y -i $P/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO $DUR drop $DROP payoff $PAY voice0 $V0"; cat /tmp/bpr/music.log | tail -3

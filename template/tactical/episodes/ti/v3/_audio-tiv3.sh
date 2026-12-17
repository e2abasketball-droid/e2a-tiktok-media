#!/bin/bash
# COACHING CHALLENGE V3 audio (run from template/): same chain as Triple Impact V2 (_audio-tiv2.sh): light polish, B's own
# trap_a bed, gentle ducking (audio-mix.json V2), one fixed gain to -14 LUFS, limiter for TP <= -1. No ball-bounce sound.
set -e
V=tactical/episodes/ti/v3; O=public/ti/v3/b; mkdir -p /tmp/tiv3 $O
META=$(python3 $V/_voice-tiv3.py); echo "$META" > /tmp/tiv3/voice.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/tiv3/voice.json'))['duration'])")
PAY=$(python3 -c "import json;w=json.load(open('$V/tiv3b.words.json'));print([x['start'] for x in w if x['text']=='Protect'][0])")
DROP=$(python3 -c "import json;w=json.load(open('$V/tiv3b.words.json'));print([x['start'] for x in w if x['text']=='But'][0])")
ffmpeg -v error -y -i public/ti/v3/voice-tiv3b.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1" -ar 48000 -c:a pcm_s24le $O/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/tiv3b.words.json --story tactical --track ${TRACK:-trap_a} \
  --out $O/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $O/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i $O/voice.proc.wav -i $O/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/tiv3/sum.wav
I=$(ffmpeg -nostats -i /tmp/tiv3/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/tiv3/sum.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/mix.final.wav
echo "AUDIO V3 B dur $DUR drop $DROP payoff $PAY sum $I LUFS gain $G dB"
ffmpeg -nostats -i $O/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3

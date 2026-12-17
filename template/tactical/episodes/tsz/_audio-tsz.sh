#!/bin/bash
# TRIPLE SCREEN ZONE OVERLOAD audio (run from template/). Audio-first chain (same as 2-3 Zone V2), no gate, no silence trimming,
# no time stretch, no ball-bounce SFX:
#  1 voice = the ONE continuous take as one file (tsz/_voice-tsz.py --part main)
#  2 voice polish: HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, de-esser, moderate compression 2.6:1 soft knee
#  3 original E2A bed (music/e2a_music.py, --no-sfx, --soft-edges), continuous (silenceBeforePayoff 0), ducked under the voice
#  4 sum, one fixed gain to -14 LUFS, true-peak limiter at -1.5 dBFS (peaks only)
set -e
V=tactical/episodes/tsz
mkdir -p /tmp/tsz public/tsz
python3 tactical/episodes/_gen-tsz-reel.py --out /tmp/tsz/props.json --voice tsz/mix.final.wav > /tmp/tsz/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/tsz/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(round(json.load(open('/tmp/tsz/meta.json'))['cuts']['low'],2))")
PAY=$(python3 -c "import json;w=json.load(open('$V/tsz.words.json'));print([x['start'] for x in w if x['text']=='threats.'][0])")
python3 $V/_voice-tsz.py --part main --duration $DUR
ffmpeg -v error -y -i public/tsz/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-26dB:ratio=2.6:attack=4:release=150:knee=4:makeup=1" -ar 48000 -c:a pcm_s24le public/tsz/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/tsz.words.json --story tactical --track ${TRACK:-drive_a} \
  --out public/tsz/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/tsz/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/tsz/voice.proc.wav -i public/tsz/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/tsz/sum.wav
I=$(ffmpeg -nostats -i /tmp/tsz/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/tsz/sum.wav -af "volume=${G}dB,alimiter=limit=-1.5dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/tsz/mix.final.wav
echo "AUDIO dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i public/tsz/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2

#!/bin/bash
# STACK PICK-AND-ROLL REMASTERED V2 audio (same take, same chain as V1; only the music drop follows the V2 read-A cut) (run from template/). Audio-first chain (same as tsz V2 / z23 V2): no gate, no silence
# trimming, no time stretch, NO ball-bounce SFX.
#  1 voice = the ONE continuous take, main part, as one file (stkr/_voice-stkr.py --part main)
#  2 voice polish: HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, de-esser, moderate compression 2.6:1 soft knee
#  3 original E2A bed (music/e2a_music.py --no-sfx --soft-edges), continuous (silenceBeforePayoff 0), ducked under the voice
#  4 sum, one fixed gain to -14 LUFS, true-peak limiter at -1.5 dBFS (peaks only)
set -e
V=tactical/episodes/stkr
mkdir -p /tmp/stkr public/stkr/v2
python3 tactical/episodes/_gen-stkr-reel-v2.py --out /tmp/stkr/props-v2.json --voice stkr/v2/mix.final.wav > /tmp/stkr/meta-v2.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/stkr/meta-v2.json'))['duration'])")
DROP=$(python3 -c "import json;print(round(json.load(open('/tmp/stkr/meta-v2.json'))['cuts']['r1'],2))")
PAY=$(python3 -c "import json;w=json.load(open('$V/stkr.words.json'));print([x['start'] for x in w if x['text']=='One'][0])")
python3 $V/_voice-stkr.py --part main --duration $DUR
ffmpeg -v error -y -i public/stkr/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-26dB:ratio=2.6:attack=4:release=150:knee=4:makeup=1" -ar 48000 -c:a pcm_s24le public/stkr/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/stkr.words.json --story tactical --track ${TRACK:-drive_a} \
  --out public/stkr/v2/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/stkr/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/stkr/voice.proc.wav -i public/stkr/v2/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/stkr/sum-v2.wav
I=$(ffmpeg -nostats -i /tmp/stkr/sum-v2.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/stkr/sum-v2.wav -af "volume=${G}dB,alimiter=limit=-1.5dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/stkr/v2/mix.final.wav
echo "AUDIO dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i public/stkr/v2/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2

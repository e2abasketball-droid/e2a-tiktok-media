#!/bin/bash
# TRIPLE IMPACT V2 audio = E2A AUDIO SYSTEM V2 (run from template/): tactical/episodes/ti/v2/_audio-tiv2.sh a|b|c
#  1 voice = ONE continuous take used as is (_voice-tiv2.py): no inserted pauses, no gate, no trimming inside the narration
#  2 light polish: HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, gentle de-esser, 2:1 compression (no pumping, dynamics kept)
#  3 original E2A bed, one track per version (A cine_a, B trap_a, C drive_b), GENTLE DUCKING (central audio-mix.json V2:
#    duckDb 4, pauseMinSec 1.0): the music no longer jumps up in every short pause of the narration (V1 cause D)
#  4 sum, ONE fixed gain to -14 LUFS, peak limiter at -2.2 dBFS only for true peak <= -1 dBTP. No ball-bounce sound.
set -e
v=$1
case $v in a) TRACK=${TRACK:-cine_a}; PAYW=Same;; b) TRACK=${TRACK:-trap_a}; PAYW=Different;; c) TRACK=${TRACK:-drive_b}; PAYW=Same;; esac
V=tactical/episodes/ti/v2
mkdir -p /tmp/tiv2 public/ti/v2/$v
META=$(python3 $V/_voice-tiv2.py --ver $v); echo "$META" > /tmp/tiv2/voice-$v.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/tiv2/voice-$v.json'))['duration'])")
PAY=$(python3 -c "import json;w=json.load(open('$V/tiv2$v.words.json'));print([x['start'] for x in w if x['text']=='$PAYW'][0])")
DROP=$(python3 -c "import json;w=json.load(open('$V/tiv2$v.words.json'));print([x['start'] for x in w if x['text'] in ('Move','Try','Now')][-1])")
ffmpeg -v error -y -i public/ti/v2/voice-tiv2$v.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1" -ar 48000 -c:a pcm_s24le public/ti/v2/$v/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/tiv2$v.words.json --story tactical --track $TRACK \
  --out public/ti/v2/$v/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/ti/v2/$v/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/ti/v2/$v/voice.proc.wav -i public/ti/v2/$v/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/tiv2/sum-$v.wav
I=$(ffmpeg -nostats -i /tmp/tiv2/sum-$v.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/tiv2/sum-$v.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/ti/v2/$v/mix.final.wav
echo "AUDIO $v track $TRACK dur $DUR drop $DROP payoff $PAY sum $I LUFS gain $G dB"
ffmpeg -nostats -i public/ti/v2/$v/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3

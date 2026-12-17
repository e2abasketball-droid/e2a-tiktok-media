#!/bin/bash
# PROJECT TRIPLE IMPACT audio, one version per call (run from template/): tactical/episodes/ti/_audio-ti.sh a|b|c
# Audio-first chain (same as stkr V2 / z23 V2): no gate, no silence trimming, no time stretch, NO ball-bounce SFX.
#  1 voice = the ONE continuous take of the version, pauses only between sentences (_voice-ti.py), padded to the reel length
#  2 voice polish: HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, de-esser, moderate compression 2.6:1 soft knee
#  3 original E2A bed (music/e2a_music.py --no-sfx --soft-edges), one DIFFERENT track per version (A cine_a, B trap_a, C drive_b),
#    same mix rules for all three (ducking under the voice, silenceBeforePayoff 0)
#  4 sum, one fixed gain to -14 LUFS, limiter at -2.2 dBFS so the TRUE peak stays <= -1 dBTP (peaks only)
set -e
v=$1
case $v in a) TRACK=${TRACK:-cine_a}; DROPK=morph; PAYW=Same;; b) TRACK=${TRACK:-trap_a}; DROPK=s8; PAYW=Different;; c) TRACK=${TRACK:-drive_b}; DROPK=t1; PAYW=Same;; esac
V=tactical/episodes/ti
mkdir -p /tmp/ti public/ti/$v
python3 tactical/episodes/_gen-ti-$v.py --out /tmp/ti/props-$v.json --voice ti/$v/mix.final.wav > /tmp/ti/meta-$v.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/ti/meta-$v.json'))['duration'])")
DROP=$(python3 -c "import json;print(round(json.load(open('/tmp/ti/meta-$v.json'))['cuts']['$DROPK'],2))")
PAY=$(python3 -c "import json;w=json.load(open('$V/$v/ti$v.words.json'));print([x['start'] for x in w if x['text']=='$PAYW'][0])")
python3 $V/_voice-ti.py --ver $v --duration $DUR > /dev/null
ffmpeg -v error -y -i public/ti/voice-ti$v.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-26dB:ratio=2.6:attack=4:release=150:knee=4:makeup=1" -ar 48000 -c:a pcm_s24le public/ti/$v/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/$v/ti$v.words.json --story tactical --track $TRACK \
  --out public/ti/$v/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/ti/$v/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/ti/$v/voice.proc.wav -i public/ti/$v/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/ti/sum-$v.wav
I=$(ffmpeg -nostats -i /tmp/ti/sum-$v.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/ti/sum-$v.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/ti/$v/mix.final.wav
echo "AUDIO $v track $TRACK dur $DUR drop $DROP payoff $PAY sum $I LUFS gain $G dB"
ffmpeg -nostats -i public/ti/$v/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3

#!/bin/bash
# STACK PnR REMASTERED V2 TRIAL audio (run from template/): the SAME take (hook B part + main part, 0 credits), same chain as V1/V2:
# voice polish, continuous E2A bed (no SFX, no ball bounce), one gain to -14 LUFS, limiter -1.5 dBFS.
set -e
V=tactical/episodes/stkr
mkdir -p /tmp/stkr public/stkr/v2
python3 tactical/episodes/_gen-stkr-trial-v2.py --out /tmp/stkr/props-trial.json > /tmp/stkr/meta-trial.json
J() { python3 -c "import json;print(json.load(open('/tmp/stkr/meta-trial.json'))['$1'])"; }
DUR=$(J duration); CUT=$(J voice_cut); AT=$(J voice_at); DROP=$(J drop_at); PAY=$(J payoff_at)
python3 $V/_voice-stkr.py --part hookb --duration 6 > /dev/null
python3 $V/_voice-stkr.py --part main --duration 31 > /dev/null
ffmpeg -v error -y -i public/stkr/voice-hookb.wav -i public/stkr/voice.wav -filter_complex \
 "[0:a]atrim=0:${AT},asetpts=N/SR/TB[a];[1:a]atrim=start=${CUT},asetpts=N/SR/TB[b];[a][b]concat=n=2:v=0:a=1,apad,atrim=0:${DUR}" -ar 48000 -c:a pcm_f32le /tmp/stkr/voice-trial.wav
ffmpeg -v error -y -i /tmp/stkr/voice-trial.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-26dB:ratio=2.6:attack=4:release=150:knee=4:makeup=1" -ar 48000 -c:a pcm_s24le public/stkr/v2/voice-trial.proc.wav
python3 -c "
import json;m=json.load(open('/tmp/stkr/props-trial.json'))['episode']['words'];json.dump(m,open('/tmp/stkr/trial.words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/stkr/trial.words.json --story tactical --track ${TRACK:-hiphop_a} \
  --out public/stkr/v2/trial-music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/stkr/v2/voice-trial.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/stkr/v2/voice-trial.proc.wav -i public/stkr/v2/trial-music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/stkr/sum-trial.wav
I=$(ffmpeg -nostats -i /tmp/stkr/sum-trial.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/stkr/sum-trial.wav -af "volume=${G}dB,alimiter=limit=-1.5dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/stkr/v2/trial-mix.final.wav
echo "TRIAL AUDIO dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i public/stkr/v2/trial-mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2

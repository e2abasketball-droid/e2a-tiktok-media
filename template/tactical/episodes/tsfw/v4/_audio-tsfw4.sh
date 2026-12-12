#!/bin/bash
# Two Screens V01-V03 audio (run from template/): bash tactical/episodes/tsfw/v4/_audio-tsfw4.sh 01|02|03
# placed voice (one take, only silent gaps lengthened) -> light polish -> own music bed (--no-sfx: no bounces) -> SFX stems from
# the Sound Design Library anchored to the edit -> amix normalize=0 -> ONE fixed gain to -14 LUFS + limiter (TP <= -1) -> gate.
# V01 hype_a (aggressive) / V02 trap_b (quiz) / V03 susp_b (defensive dilemma)
set -e
v=$1; V=tactical/episodes/tsfw/v4; O=public/tsfw4/v$v; W=/tmp/tsfw4; mkdir -p $W $O
case $v in 01) TR=${TRACK:-hype_a};; 02) TR=${TRACK:-trap_b};; 03) TR=${TRACK:-susp_b};; esac
python3 tactical/episodes/_gen-tsfw4.py --v $v --out $W/props-$v.json > $W/meta-$v.json
read DUR DROP PAY < <(python3 -c "
import json;m=json.load(open('$W/meta-$v.json'));c=m['cuts']
k={'01':('r1','r3b'),'02':('q1','a3'),'03':('choose','cost')}['$v'];print(m['duration'],c[k[0]],c[k[1]])")
ffmpeg -v error -y -i $O/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1,apad=whole_dur=$DUR" -ar 48000 -c:a pcm_s24le $O/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/v$v.words.json --story tactical --track $TR \
  --out $O/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $O/voice.proc.wav --no-sfx --soft-edges > /dev/null
python3 $V/_sfx-tsfw4.py $v $W/meta-$v.json
python3 ../tools/audio/e2a_sound_events.py render $O/events.json --out $O/sfx > $W/sfx-$v.log
ffmpeg -v error -y -i $O/voice.proc.wav -i $O/music.mp3 -i $O/sfx/sfx_sum.wav -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo[s];[v][m][s]amix=inputs=3:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le $W/sum-$v.wav
I=$(ffmpeg -nostats -i $W/sum-$v.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i $W/sum-$v.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/mix.final.wav
echo "AUDIO tsfw4 $v track $TR dur $DUR drop $DROP payoff $PAY sum $I LUFS gain $G dB"
ffmpeg -nostats -i $O/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
python3 ../tools/audio/e2a_audio_gate.py --events $O/sfx/events.resolved.json --music $O/music.mp3 --mix $O/mix.final.wav --version TSFW-V$v --md $O/gate-mix.md | tail -6

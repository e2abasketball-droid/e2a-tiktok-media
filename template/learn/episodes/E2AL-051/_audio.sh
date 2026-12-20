#!/bin/bash
# E2AL-051 audio (from template/) = E2A AUDIO SYSTEM V2 (same chain as Triple Impact V2):
#  1 voice = the ONE continuous Nathaniel take as is (_voice.py: lead-in/tail only, no inserted pauses, no gate)
#  2 light polish: HPF 70 Hz, -1.5 dB @250 Hz, +1.5 dB @3.2 kHz, gentle de-esser, 2:1 compression
#  3 original E2A bed (music/e2a_music.py, synthesised, --no-sfx: no squeak, swish or ball bounce), GENTLE DUCKING from
#    audio-mix.json V2 (duckDb 4 / bass 3, pauseMinSec 1.0)
#  4 sum, ONE fixed gain to -14 LUFS, peak limiter -2.2 dBFS for true peak <= -1 dBTP
set -e
E=learn/episodes/E2AL-051; T=/tmp/e2al51; P=public/e2al051
mkdir -p $T
python3 $E/_voice_v3.py   # V3: orig take + patch-v3 sentences + E2AL-001 outro line
python3 $E/_gen-e2al051.py --voice e2al051/voice.wav --out $T/props-v.json --meta $T/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('$T/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('$T/meta.json'))['cuts']['ch1'])")
PAY=$(python3 -c "import json;print(json.load(open('$T/meta.json'))['cuts']['summary'])")
python3 -c "import json;w=json.load(open('$E/e2al051.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('$T/music-words.json','w'))"
ffmpeg -v error -y -i $P/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1" -ar 48000 -c:a pcm_s24le $P/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $T/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out $P/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $PAY --history "" --voice $P/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i $P/voice.proc.wav -i $P/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo,volume=${E2AL_MUSIC_DB:-0}dB[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le $T/sum.wav
I=$(ffmpeg -nostats -i $T/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i $T/sum.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO dur $DUR drop $CH1 payoff $PAY sum $I LUFS gain $G dB"
ffmpeg -nostats -i $P/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3

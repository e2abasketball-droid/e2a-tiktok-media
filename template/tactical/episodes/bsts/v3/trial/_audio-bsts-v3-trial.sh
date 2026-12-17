#!/bin/bash
# BOX SCREEN THE SCREENER V3 audio (run from template/): tactical/episodes/bsts/v3/_audio-bsts-v3.sh
# TRIAL: NEW Nathaniel take (owner OK 12 Dec): public/bsts/v3/nathaniel-bsts-v3-trial-raw.mp3, used AS IS from 0 (no cut, no pause,
# no stretch) + END s after the last word. Same chain as V2: light polish -> music bed (--no-sfx) -> SFX stems from the E2A
# Sound Design Library -> amix normalize=0 -> ONE fixed gain to -14 LUFS + limiter (TP <= -1) -> Audio Quality Gate.
set -e
V=tactical/episodes/bsts/v3/trial; O=public/bsts/v3/trial; mkdir -p /tmp/bsts3 $O
TR=${TRACK:-hiphop_a}
python3 $V/_gen-bsts-v3-trial.py --out /tmp/bsts3/a-props.json > /tmp/bsts3/a-meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/bsts3/a-meta.json'))['duration'])")
DROP=$(python3 -c "import json;m=json.load(open('/tmp/bsts3/a-meta.json'));print(m['cuts']['w'])")
PAY=$(python3 -c "import json;m=json.load(open('/tmp/bsts3/a-meta.json'));print(m['cuts']['r'])")
ffmpeg -v error -y -i public/bsts/v3/nathaniel-bsts-v3-trial-raw.mp3 -ac 1 -ar 48000 -af "apad,atrim=0:$DUR,afade=t=out:st=$(python3 -c "print($DUR-0.25)"):d=0.25" -c:a pcm_s24le $O/voice.wav
ffmpeg -v error -y -i $O/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1" -ar 48000 -c:a pcm_s24le $O/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/bsts-v3-trial.words.json --story tactical --track $TR \
  --out $O/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $O/voice.proc.wav --no-sfx --soft-edges > /dev/null
python3 $V/_sfx-bsts-v3-trial.py /tmp/bsts3/a-props.json
python3 ../tools/audio/e2a_sound_events.py render $O/events.json --out $O/sfx > /tmp/bsts3/a-sfx.log
ffmpeg -v error -y -i $O/voice.proc.wav -i $O/music.mp3 -i $O/sfx/sfx_sum.wav -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo[s];[v][m][s]amix=inputs=3:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/bsts3/a-sum.wav
I=$(ffmpeg -nostats -i /tmp/bsts3/a-sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/bsts3/a-sum.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/mix.final.wav
echo "AUDIO bsts-v3-trial track $TR dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i $O/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
python3 ../tools/audio/e2a_audio_gate.py --events $O/sfx/events.resolved.json --music $O/music.mp3 --mix $O/mix.final.wav --version BSTS-V3-TRIAL --md $O/gate-mix.md | tail -4

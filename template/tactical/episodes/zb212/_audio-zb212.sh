#!/bin/bash
# ZONE BREAKER audio for one version (run from template/): _audio-zb212.sh a|b|c
# voice (continuous take, never cut) -> light polish -> own music bed per version (--no-sfx: no bounces) -> SFX stems from
# the Sound Design Library (events anchored to the edit) -> amix normalize=0 -> ONE fixed gain to -14 LUFS + limiter (TP <= -1)
# -> Audio Quality Gate. A hype_a (aggressive) / B trap_b (decisions) / C susp_b (mystery, blind spot).
set -e
v=$1; V=tactical/episodes/zb212; O=public/zb212/$v; mkdir -p /tmp/zb $O
case $v in a) TR=${TRACK:-hype_a};; b) TR=${TRACK:-trap_b};; c) TR=${TRACK:-susp_b};; esac
python3 $V/_voice-zb212.py $v > /tmp/zb/voice-$v.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/zb/voice-$v.json'))['duration'])")
python3 $V/_gen-zb212-$v.py --out /tmp/zb/props-$v.json > /tmp/zb/meta-$v.json
DROP=$(python3 -c "import json;m=json.load(open('/tmp/zb/meta-$v.json'));print(m['cuts']['s2'])")
PAY=$(python3 -c "import json;m=json.load(open('/tmp/zb/meta-$v.json'));print(m['cuts']['close'])")
ffmpeg -v error -y -i $O/voice.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1" -ar 48000 -c:a pcm_s24le $O/voice.proc.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/zb212$v.words.json --story tactical --track $TR \
  --out $O/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $O/voice.proc.wav --no-sfx --soft-edges > /dev/null
python3 $V/_sfx-zb212.py $v /tmp/zb/props-$v.json
python3 ../tools/audio/e2a_sound_events.py render $O/events.json --out $O/sfx > /tmp/zb/sfx-$v.log
ffmpeg -v error -y -i $O/voice.proc.wav -i $O/music.mp3 -i $O/sfx/sfx_sum.wav -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo[s];[v][m][s]amix=inputs=3:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/zb/sum-$v.wav
I=$(ffmpeg -nostats -i /tmp/zb/sum-$v.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/zb/sum-$v.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/mix.final.wav
echo "AUDIO zb212 $v track $TR dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i $O/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
python3 ../tools/audio/e2a_audio_gate.py --events $O/sfx/events.resolved.json --music $O/music.mp3 --mix $O/mix.final.wav --version $(python3 -c "import json;print(json.load(open('$O/events.json'))['version'])") --md $O/gate-mix.md | tail -4

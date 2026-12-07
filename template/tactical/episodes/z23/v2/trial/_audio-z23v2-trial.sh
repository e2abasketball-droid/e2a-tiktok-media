#!/bin/bash
# TRIAL variant audio (from template/): SAME continuous Nathaniel take, same voice chain as V2 (public/z23v2/voice.proc.wav, no
# regeneration, no cuts), different original E2A bed (trap_b, --no-sfx), continuous; one fixed gain to -14 LUFS, limiter -1.5 dB.
set -e
V=tactical/episodes/z23/v2; P=public/z23v2/trial; mkdir -p $P /tmp/z23t
python3 tactical/episodes/_gen-z23-reel-v2-trial.py --out /tmp/z23t/props0.json --voice z23v2/trial/mix.final.wav > /tmp/z23t/meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/z23v2/meta.json'))['duration'])")
DROP=$(python3 -c "import json;print(round(json.load(open('/tmp/z23v2/meta.json'))['cuts']['rev'],2))")
PAY=$(python3 -c "import json;w=json.load(open('$V/z23v2.words.json'));print([x['start'] for x in w if x['text']=='Five'][0])")
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $V/z23v2.words.json --story tactical --track ${TRACK:-trap_b} \
  --out $P/music.mp3 --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice public/z23v2/voice.proc.wav --no-sfx --soft-edges > /dev/null
ffmpeg -v error -y -i public/z23v2/voice.proc.wav -i $P/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le /tmp/z23t/sum.wav
I=$(ffmpeg -nostats -i /tmp/z23t/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/z23t/sum.wav -af "volume=${G}dB,alimiter=limit=-1.5dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
echo "AUDIO dur $DUR sum $I LUFS gain $G dB"

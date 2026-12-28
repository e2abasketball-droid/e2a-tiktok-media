#!/bin/bash
# THE EUROPEAN WAY EP02 (Luka) audio: ONE Nathaniel take (never regenerate) + original E2A cinematic bed (e2a_music.py, --no-sfx:
# no squeak/swish/crowd/bounce) + sparse documentary SFX (impact/whoosh/whip/bass_hit only) -> voice-dynamics --preserve ->
# fixed gain to -14 LUFS + true-peak limiter (no bus compression). Usage: DUR=<seconds> bash _audio-ep02.sh
set -e
cd "$(dirname "$0")/../../.."
E=documentary/european-way/ep02; P=public/european-way-ep02; DUR=${DUR:?set DUR}
ffmpeg -v error -y -i $P/nathaniel-ep02-take-raw.mp3 -ar 48000 -ac 1 $P/voice.wav
DROP=$(python3 -c "import json;w=json.load(open('$E/words.json'));print([x['start'] for x in w if x['text'].lower().startswith('then')][0])")
PAY=$(python3 -c "import json,re;w=json.load(open('$E/words.json'));n=[re.sub('[^a-z]','',x['text'].lower()) for x in w];i=[k for k in range(len(n)-1) if n[k]=='euroleague' and n[k+1]=='champion'][0];print(w[i]['start'])")
[ -f $P/music.mp3 ] || python3 ../music/e2a_music.py --words $E/words.json --story record --track ${TRACK:-cine_a} --out /tmp/ep02-music-raw.mp3 \
  --duration $DUR --drop-at $DROP --payoff-at $PAY --history "" --voice $P/voice.wav --no-sfx > /dev/null
[ -f $P/music.mp3 ] || ffmpeg -v error -y -i /tmp/ep02-music-raw.mp3 -b:a 256k $P/music.mp3
python3 $E/_sfx-ep02.py --words $E/words.json --out $P/sfx.wav --duration $DUR
python3 scripts/voice-dynamics.py --voice $P/voice.wav --words $E/words.json --curve ${CURVE:-documentary/european-way/curve.json} --out $P/voice.mix.wav \
  --preserve --music-gain ${MUSIC_GAIN:-5.0} --music $P/music.mp3 --mix-out /tmp/ep02-mix-vm.wav --mix-lufs -14.6 --duration $DUR \
  --report /tmp/ep02-vd.json > /dev/null
ffmpeg -v error -y -i /tmp/ep02-mix-vm.wav -i $P/sfx.wav -filter_complex "[1:a]volume=${SFX_GAIN:-0.0}dB[s];[0:a][s]amix=inputs=2:normalize=0:duration=first" -ar 48000 /tmp/ep02-mix.wav
I=$(ffmpeg -hide_banner -i /tmp/ep02-mix.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -v error -y -i /tmp/ep02-mix.wav -af "volume=${G}dB,alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P/mix.final.wav
ffmpeg -hide_banner -i $P/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|LRA:|Peak:"

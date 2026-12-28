#!/bin/bash
# THE EUROPEAN WAY V02 audio (same take, same V01 music bed, new V02 SFX stem): ONE Nathaniel take (never regenerate), original E2A cinematic bed (music/e2a_music.py cine_a,
# --no-sfx: no squeak/swish/crowd/bounce), sparse documentary SFX from template/public/sfx (impact, whoosh, tick, whip only:
# never bounce/squeak/swish/rim/crowd), voice-dynamics --preserve, -14 LUFS, true-peak limiter (no bus compression).
set -e
cd "$(dirname "$0")/../.."
E=documentary/european-way; P=public/european-way; P2=public/european-way-v2; DUR=${DUR:-57.9}
ffmpeg -v error -y -i $P/nathaniel-ew-take-raw.mp3 -ar 48000 -ac 1 $P/voice.wav
[ -f $P/music.mp3 ] || python3 ../music/e2a_music.py --words $E/ew.words.json --story record --track cine_a --out /tmp/ew-music-raw.mp3 \
  --duration $DUR --drop-at 7.44 --payoff-at 45.52 --history "" --voice $P/voice.wav --no-sfx > /dev/null
[ -f $P/music.mp3 ] || ffmpeg -v error -y -i /tmp/ew-music-raw.mp3 -b:a 256k $P/music.mp3
python3 $E/_sfx-ew-v02.py --words $E/ew.words.json --out $P2/sfx.wav --duration $DUR
python3 scripts/voice-dynamics.py --voice $P/voice.wav --words $E/ew.words.json --curve $E/curve.json --out $P/voice.mix.wav \
  --preserve --music-gain ${MUSIC_GAIN:-5.0} --music $P/music.mp3 --mix-out /tmp/ew-mix-vm.wav --mix-lufs -14.6 --duration $DUR \
  --report /tmp/ew-v02-vd.json > /dev/null
ffmpeg -v error -y -i /tmp/ew-mix-vm.wav -i $P2/sfx.wav -filter_complex "[1:a]volume=${SFX_GAIN:-0.0}dB[s];[0:a][s]amix=inputs=2:normalize=0:duration=first" -ar 48000 /tmp/ew-mix.wav
# fixed gain to -14 LUFS integrated, then the true-peak limiter
I=$(ffmpeg -hide_banner -i /tmp/ew-mix.wav -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | grep "I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -v error -y -i /tmp/ew-mix.wav -af "volume=${G}dB,alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $P2/mix.final.wav
ffmpeg -hide_banner -i $P2/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary | grep -E "I:|LRA:|Peak:"

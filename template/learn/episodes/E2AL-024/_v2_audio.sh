#!/bin/bash
# E2AL-024 V2 audio (from template/), owner QA 13 Dec 2026: the SAME Nathaniel take and the SAME music bed as V1
# (public/e2al024/music.mp3, committed), only the SYS-11 cut of "In lesson twenty-three," (_v2_cut.py: later words keep
# their V1 times). Same chain as _audio.sh: voice-dynamics --preserve, mix -14 LUFS, 4x oversampled limiter.
set -e
python3 learn/episodes/E2AL-024/_voice.py
python3 learn/episodes/E2AL-024/_v2_cut.py
python3 -c "import json;c=json.load(open('learn/episodes/E2AL-024/curve.json'));c['lines'][1][0]='We attacked it. Now, we build it, one rule at a time.';json.dump(c,open('learn/episodes/E2AL-024/curve.v2.json','w'),indent=1)"
DUR=$(python3 -c "import json;print(json.load(open('learn/episodes/E2AL-024/e2al024.meta.json'))['duration'])")
python3 scripts/voice-dynamics.py --voice public/e2al024/voice.v2.wav --words learn/episodes/E2AL-024/e2al024.v2.words.json \
  --curve learn/episodes/E2AL-024/curve.v2.json --out public/e2al024/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al024/music.mp3 --mix-out public/e2al024/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-024/voice-dynamics.v2.json
ffmpeg -v error -y -i public/e2al024/mix.wav -af "volume=1.4dB,aresample=192000,alimiter=limit=-2.3dB:level=disabled:attack=1:release=80:asc=1,aresample=48000" -c:a pcm_s24le public/e2al024/mix.final.wav
ffmpeg -hide_banner -i public/e2al024/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -A10 Summary | grep -E "I:|Peak:"
echo "AUDIO V2 $DUR"

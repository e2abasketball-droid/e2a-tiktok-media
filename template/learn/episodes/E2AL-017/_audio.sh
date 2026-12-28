#!/bin/bash
# E2AL-017 audio (from template/), same chain as E2AL-001: voice fit from the ONE take (silence only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al17
python3 learn/episodes/E2AL-017/_voice.py
python3 learn/episodes/E2AL-017/_gen-e2al017.py --voice e2al017/voice.wav --out /tmp/e2al17/props-v.json --meta /tmp/e2al17/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al17/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al17/meta.json'))['cuts']['ch1'])")
CH10=$(python3 -c "import json;print(json.load(open('/tmp/e2al17/meta.json'))['cuts']['ch10'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-017/e2al017.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al17/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al17/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al017/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH10 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al17/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al017/voice.wav --words learn/episodes/E2AL-017/e2al017.fit.words.json \
  --curve learn/episodes/E2AL-017/curve.json --out public/e2al017/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al017/music.mp3 --mix-out public/e2al017/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-017/voice-dynamics.json
ffmpeg -v error -y -i public/e2al017/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al017/mix.final.wav
echo "AUDIO $DUR"

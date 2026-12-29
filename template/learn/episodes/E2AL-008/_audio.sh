#!/bin/bash
# E2AL-008 audio (from template/): voice fit from the ONE take (silence inserted only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al8
python3 learn/episodes/E2AL-008/_voice_v8.py   # V8: 8 Dec take + V4 patch + V7 take + chapter take + V8 take (29 Dec) + E2AL-001 closing line
python3 learn/episodes/E2AL-008/_gen-e2al008.py --voice e2al008/voice.wav --out /tmp/e2al8/props-v.json --meta /tmp/e2al8/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al8/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al8/meta.json'))['cuts']['ch1'])")
CH11=$(python3 -c "import json;print(json.load(open('/tmp/e2al8/meta.json'))['cuts']['ch10'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-008/e2al008.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al8/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al8/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al008/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH11 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al8/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al008/voice.wav --words learn/episodes/E2AL-008/e2al008.fit.words.json \
  --curve learn/episodes/E2AL-008/curve_v8.json --out public/e2al008/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al008/music.mp3 --mix-out public/e2al008/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-008/voice-dynamics.json
ffmpeg -v error -y -i public/e2al008/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al008/mix.final.wav
echo "AUDIO $DUR"

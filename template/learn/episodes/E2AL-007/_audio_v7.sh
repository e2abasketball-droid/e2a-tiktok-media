#!/bin/bash
# V7 (29 Dec): voice fit v7 (take v7 + order_v7), curve v7
# V6 (28 Dec): same chain, V6 voice fit (third take + order) and its curve; music regenerated to the new length (no credits)
# E2AL-007 audio (from template/), same chain as E2AL-001: voice fit from the ONE take (silence only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al7
python3 learn/episodes/E2AL-007/_voice_v7.py
# V4 gate (16 Dec audit): no voiced remnant / clipped onset next to the inserted silence
python3 learn/tools/splice_edge_audit.py public/e2al007/voice.wav --words learn/episodes/E2AL-007/e2al007.fit.words.json
python3 learn/episodes/E2AL-007/_gen-e2al007.py --voice e2al007/voice.wav --out /tmp/e2al7/props-v.json --meta /tmp/e2al7/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al7/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al7/meta.json'))['cuts']['ch1'])")
CH10=$(python3 -c "import json;print(json.load(open('/tmp/e2al7/meta.json'))['cuts']['ch10'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-007/e2al007.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al7/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al7/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al007/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH10 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al7/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al007/voice.wav --words learn/episodes/E2AL-007/e2al007.fit.words.json \
  --curve learn/episodes/E2AL-007/curve_v7.json --out public/e2al007/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al007/music.mp3 --mix-out public/e2al007/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-007/voice-dynamics-v7.json
ffmpeg -v error -y -i public/e2al007/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al007/mix.final.wav
echo "AUDIO $DUR"

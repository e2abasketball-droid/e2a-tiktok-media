#!/bin/bash
# E2AL-015 audio (from template/), same chain as E2AL-001: voice fit from the ONE take (silence only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al15
python3 learn/episodes/E2AL-015/_voice_v3.py
python3 learn/episodes/E2AL-015/_voice_v5.py   # V5: TTS glitch in "goes" (line 45) replaced by the 28 Dec take
# V3 gate: no voiced remnant / clipped onset next to an inserted silence
python3 learn/tools/splice_edge_audit.py public/e2al015/voice.wav --words learn/episodes/E2AL-015/e2al015.fit.words.json
python3 learn/episodes/E2AL-015/_gen-e2al015.py --voice e2al015/voice.wav --out /tmp/e2al15/props-v.json --meta /tmp/e2al15/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al15/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al15/meta.json'))['cuts']['ch1'])")
PAY=$(python3 -c "import json;print(json.load(open('/tmp/e2al15/meta.json'))['cuts']['ch10'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-015/e2al015.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al15/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al15/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al015/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $PAY --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al15/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al015/voice.wav --words learn/episodes/E2AL-015/e2al015.fit.words.json \
  --curve learn/episodes/E2AL-015/curve.json --out public/e2al015/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al015/music.mp3 --mix-out public/e2al015/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-015/voice-dynamics.json
ffmpeg -v error -y -i public/e2al015/mix.wav -af "volume=1.4dB,aresample=192000,alimiter=limit=-2.3dB:level=disabled:attack=1:release=80:asc=1,aresample=48000" -c:a pcm_s24le public/e2al015/mix.final.wav
# 4x oversampled limiter (E2AL-009): keeps the AAC 320k master under -1 dBTP
echo "AUDIO $DUR"

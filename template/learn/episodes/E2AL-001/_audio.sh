#!/bin/bash
# E2AL-001 audio (from template/): voice fit from the ONE take (silence inserted only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al
python3 learn/episodes/E2AL-001/_voice.py
# V7 (16 Dec, audio audit): every splice edge is repaired and AUDITED before the mix (same root fix as E2AL-004 V5/V6).
# splice_edge_fix removes isolated bursts left at the end of original pieces ('Now' 1:46.9, 'An' 3:15.8, previously
# masked by hand in the V5 mix) and restores clipped onsets (exact match in the original take: 2:04.1, 2:21.3, 2:28.6,
# 3:27.5); splice_edge_audit is a GATE (exit 1 on any remnant).
python3 learn/tools/splice_edge_fix.py --voice public/e2al001/voice.wav --take public/e2al001/take-raw.mp3 \
  --splice learn/episodes/E2AL-001/v3-splice.json --out /tmp/e2al/voice.fixed.wav --report /tmp/e2al/edge_fix.json
cp /tmp/e2al/voice.fixed.wav public/e2al001/voice.wav
python3 learn/tools/splice_edge_audit.py public/e2al001/voice.wav --words learn/episodes/E2AL-001/e2al001.fit.words.json
python3 learn/episodes/E2AL-001/_gen-e2al001.py --voice e2al001/voice.wav --out /tmp/e2al/props-v.json --meta /tmp/e2al/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al/meta.json'))['cuts']['ch1'])")
CH7=$(python3 -c "import json;print(json.load(open('/tmp/e2al/meta.json'))['cuts']['ch7'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-001/e2al001.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al001/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH7 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al001/voice.wav --words learn/episodes/E2AL-001/e2al001.fit.words.json \
  --curve learn/episodes/E2AL-001/curve.json --out public/e2al001/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al001/music.mp3 --mix-out public/e2al001/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-001/voice-dynamics.json
ffmpeg -v error -y -i public/e2al001/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al001/mix.final.wav
echo "AUDIO $DUR"

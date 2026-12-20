#!/bin/bash
# E2AL-010 audio (copied from the E2AL-004 chain) (from template/), same chain as E2AL-001: voice fit from the ONE take (silence only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al10
python3 learn/episodes/E2AL-010/_voice.py
# V5 AUDIO FIX (owner 16 Dec, audit of clipped words): repair every splice edge and AUDIT it before the mix (same root fix
# as E2AL-004 V6). splice_edge_fix removes the 'Th..' remnant at 2:32.8 (its tail was faded by _voice.py, so it needs
# --faded-remnants, confirmed against the take) and restores the clipped onset of 'Every' at 2:41.6 from take-raw.mp3.
python3 learn/tools/splice_edge_fix.py --voice public/e2al010/voice.wav --take public/e2al010/take-raw.mp3 \
  --splice learn/episodes/E2AL-010/v3-splice.json --out /tmp/e2al10/voice.fixed.wav --report /tmp/e2al10/edge_fix.json --faded-remnants
cp /tmp/e2al10/voice.fixed.wav public/e2al010/voice.wav
python3 learn/tools/splice_edge_audit.py public/e2al010/voice.wav --words learn/episodes/E2AL-010/e2al010.fit.words.json
# V6 (owner 20 Dec): 'D five' -> 'D three' (same take, line 14 words) + the E2AL-001 outro line at end card + 0.6 s, 0 cr
python3 learn/episodes/E2AL-010/v6_patch.py
python3 learn/episodes/E2AL-010/_gen-e2al010.py --voice e2al010/voice.wav --out /tmp/e2al10/props-v.json --meta /tmp/e2al10/meta.json > /dev/null
cp /tmp/e2al10/meta.json learn/episodes/E2AL-010/e2al010.meta.json
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al10/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print([i['from'] for i in json.load(open('/tmp/e2al10/props-v.json'))['learn'] if i['type']=='chapter'][0])")
CH7=$(python3 -c "import json;print(json.load(open('/tmp/e2al10/meta.json'))['cuts']['ch7'])")
# V6: the music plan reads the V5 word times (saved by v6_patch.py) so the bed stays identical to V5
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('/tmp/e2al10/fit.words.v5.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al10/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al10/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al010/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH7 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al10/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al010/voice.wav --words learn/episodes/E2AL-010/e2al010.fit.words.json \
  --curve learn/episodes/E2AL-010/curve.json --out public/e2al010/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al010/music.mp3 --mix-out public/e2al010/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-010/voice-dynamics.json
ffmpeg -v error -y -i public/e2al010/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al010/mix.final.wav
echo "AUDIO $DUR"

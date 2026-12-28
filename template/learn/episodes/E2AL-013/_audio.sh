#!/bin/bash
# E2AL-013 audio (from template/): voice fit from the ONE take (silence inserted only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al13
python3 learn/episodes/E2AL-013/_voice.py
# V4 (16 Dec, audit "palabras cortadas"): repair the v3_splice edges BEFORE the mix and gate on the audit. Removes the
# remnants at 4:09.9 ("B.." of the dropped "Ball") and 4:26.3 ("O.." of "On", 15 ms -> --min-burst 0.01, verified in the
# take) and restores the clipped onset of "Rebounding" at 4:20.9 (155 ms from the original take). 0 credits, no time change.
python3 learn/tools/splice_edge_fix.py --voice public/e2al013/voice.wav --take public/e2al013/take-raw.mp3 \
  --splice learn/episodes/E2AL-013/v3-splice.json --out /tmp/e2al13/voice.fixed.wav --report /tmp/e2al13/edge_fix.json \
  --min-burst 0.01 --tail-floor -75 --faded-remnants
cp /tmp/e2al13/voice.fixed.wav public/e2al013/voice.wav
python3 learn/tools/splice_edge_audit.py public/e2al013/voice.wav --words learn/episodes/E2AL-013/e2al013.fit.words.json --min-burst 0.01
# V5 (owner 20 Dec 2026): insert the near-wing STUNT explanation (one continuous patch take, 157 cr) after line 32.
# The V4 fit above is unchanged; the insert moves the later words and writes curve.json from curve.V4.json.
python3 learn/episodes/E2AL-013/_v5_insert.py
# V8 (owner 28 Dec 2026): spoken chapter intros 2-11 + trapping as an option (base defense first) + lines 3/16/21/44
# reworded: one continuous Nathaniel patch take (818 cr), cut only in its silences, placed by _v8_insert.py.
python3 learn/episodes/E2AL-013/_v8_insert.py
python3 learn/episodes/E2AL-013/_gen-e2al013.py --voice e2al013/voice.wav --out /tmp/e2al13/props-v.json --meta /tmp/e2al13/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al13/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al13/meta.json'))['cuts']['ch2'])")
CH12=$(python3 -c "import json;print(json.load(open('/tmp/e2al13/meta.json'))['cuts']['ch11'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-013/e2al013.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al13/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al13/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al013/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH12 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al13/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al013/voice.wav --words learn/episodes/E2AL-013/e2al013.fit.words.json \
  --curve learn/episodes/E2AL-013/curve.json --out public/e2al013/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al013/music.mp3 --mix-out public/e2al013/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-013/voice-dynamics.json
ffmpeg -v error -y -i public/e2al013/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al013/mix.final.wav
echo "AUDIO $DUR"
python3 learn/episodes/E2AL-013/_v8_dropout.py public/e2al013/mix.final.wav

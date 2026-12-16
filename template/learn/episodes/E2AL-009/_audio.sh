#!/bin/bash
# E2AL-009 audio (from template/), same chain as E2AL-001: voice fit from the ONE take (silence only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al9
python3 learn/episodes/E2AL-009/_voice.py
# V5 AUDIO FIX (owner 16 Dec, word remnants / clipped onsets at V3 splice joins, same root cause as E2AL-004 V5/V6):
# splice_edge_fix removes isolated bursts left at the end of original pieces (1:14.3 'T', 2:50.1 'F', 4:41.4 'U') and
# restores clipped onsets from the original take (1:27.5 'When', 3:03.6 'A middle'); --faded-remnants (E2AL-010) also checks
# soft-faded tails against the take. splice_edge_audit is a GATE (exit 1 on any remnant). Same take, no time change.
python3 learn/tools/splice_edge_fix.py --faded-remnants --voice public/e2al009/voice.wav --take public/e2al009/take-raw.mp3 \
  --splice learn/episodes/E2AL-009/v3-splice.json --out /tmp/e2al9/voice.fixed.wav --report /tmp/e2al9/edge_fix.json
cp /tmp/e2al9/voice.fixed.wav public/e2al009/voice.wav
python3 learn/tools/splice_edge_audit.py public/e2al009/voice.wav --words learn/episodes/E2AL-009/e2al009.fit.words.json
python3 learn/episodes/E2AL-009/_gen-e2al009.py --voice e2al009/voice.wav --out /tmp/e2al9/props-v.json --meta /tmp/e2al9/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al9/meta.json'))['duration'])")
CH1=$(python3 -c "import json;print(json.load(open('/tmp/e2al9/meta.json'))['cuts']['ch1'])")
CH7=$(python3 -c "import json;print(json.load(open('/tmp/e2al9/meta.json'))['cuts']['ch11'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-009/e2al009.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al9/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al9/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al009/music.mp3 --duration $DUR --drop-at $CH1 --payoff-at $CH7 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al9/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al009/voice.wav --words learn/episodes/E2AL-009/e2al009.fit.words.json \
  --curve learn/episodes/E2AL-009/curve.json --out public/e2al009/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al009/music.mp3 --mix-out public/e2al009/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-009/voice-dynamics.json
ffmpeg -v error -y -i public/e2al009/mix.wav -af "volume=1.4dB,aresample=192000,alimiter=limit=-2.3dB:level=disabled:attack=1:release=80:asc=1,aresample=48000" -c:a pcm_s24le public/e2al009/mix.final.wav
# 4x oversampled limiter: the AAC 320k master measured TP +0.3 dBTP with the plain limiter; this gives -1.6 dBTP after AAC
echo "AUDIO $DUR"

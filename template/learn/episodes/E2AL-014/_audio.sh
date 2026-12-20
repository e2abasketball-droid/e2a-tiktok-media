#!/bin/bash
# E2AL-014 audio (from template/): voice fit from the ONE take (silence inserted only inside measured silences),
# original E2A bed (music/e2a_music.py, synthesised, no samples, --no-sfx: no squeak, swish or bounce), calm level well
# under the voice, voice-dynamics --preserve, mix at -14 LUFS integrated, true peak <= -1 dBTP.
set -e
mkdir -p /tmp/e2al14
python3 learn/episodes/E2AL-014/_voice.py
# V4 (owner 16 Dec, audit of clipped words): every splice edge is repaired and AUDITED before the mix (same root fix as
# E2AL-004 V5/V6). splice_edge_fix removes the isolated bursts left at the end of original pieces (1:19.8 'On..',
# 3:52.3 'This') and restores clipped onsets from the original take; splice_edge_audit is a GATE (exit 1 on any remnant).
# Word times do not move, so picture, captions and music stay as in V3.
python3 learn/tools/splice_edge_fix.py --voice public/e2al014/voice.wav --take public/e2al014/take-raw.mp3 \
  --splice learn/episodes/E2AL-014/v3-splice.json --out /tmp/e2al14/voice.fixed.wav --report /tmp/e2al14/edge_fix.json
cp /tmp/e2al14/voice.fixed.wav public/e2al014/voice.wav
python3 learn/tools/splice_edge_audit.py public/e2al014/voice.wav --words learn/episodes/E2AL-014/e2al014.fit.words.json
# V5 (owner 20 Dec): spoken sign-off on the end card, reused from E2A LEARN 001 (same narrator take, 0 cr)
python3 learn/episodes/E2AL-014/_outro.py public/e2al014/voice.wav
python3 learn/episodes/E2AL-014/_gen-e2al014.py --voice e2al014/voice.wav --out /tmp/e2al14/props-v.json --meta /tmp/e2al14/meta.json > /dev/null
DUR=$(python3 -c "import json;print(json.load(open('/tmp/e2al14/meta.json'))['duration'])")
CH2=$(python3 -c "import json;print(json.load(open('/tmp/e2al14/meta.json'))['cuts']['ch2'])")
CH12=$(python3 -c "import json;print(json.load(open('/tmp/e2al14/meta.json'))['cuts']['ch12'])")
# music plan: the groove must carry the end card, so its "voice end" is moved to 2.3 s before the end (chords fade out
# under the logo, no digital silence); continuous bed (no strategic drop-out before the payoff)
python3 -c "import json;w=json.load(open('learn/episodes/E2AL-014/e2al014.fit.words.json'));w[-1]['end']=round($DUR-2.3,3);json.dump(w,open('/tmp/e2al14/music-words.json','w'))"
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words /tmp/e2al14/music-words.json --story tactical --track ${E2AL_TRACK:-hiphop_a} \
  --out public/e2al014/music.mp3 --duration $DUR --drop-at $CH2 --payoff-at $CH12 --history "" --no-duck \
  --no-sfx --soft-edges --mix-json /tmp/e2al14/music-mix.json > /dev/null
python3 scripts/voice-dynamics.py --voice public/e2al014/voice.wav --words learn/episodes/E2AL-014/e2al014.fit.words.json \
  --curve learn/episodes/E2AL-014/curve.json --out public/e2al014/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al014/music.mp3 --mix-out public/e2al014/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-014/voice-dynamics.json
ffmpeg -v error -y -i public/e2al014/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al014/mix.final.wav
echo "AUDIO $DUR"

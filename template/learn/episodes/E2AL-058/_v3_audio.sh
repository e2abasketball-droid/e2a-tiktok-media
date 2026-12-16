#!/bin/bash
# E2AL-058 V3 audio (16 Dec 2026, owner audio audit "…numbers. Go — only when sure"): from template/.
# Same chain as _audio.sh, but the MUSIC is NOT regenerated: public/e2al058/music.mp3 stays the committed V1/V2 bed
# (md5 64f14c8a…; e2a_music.py reads word times, so regenerating from the corrected fit would change the bed).
# Only the voice fit changes (_voice.py GAP_WINDOW: the 1.0 s pause now sits before "Go"). 0 credits, same take.
set -e
mkdir -p /tmp/e2al58
python3 learn/episodes/E2AL-058/_voice.py
echo "64f14c8ad26c5adab1c8bb110b5f160a  public/e2al058/music.mp3" | md5sum -c -
DUR=359.61
python3 scripts/voice-dynamics.py --voice public/e2al058/voice.wav --words learn/episodes/E2AL-058/e2al058.fit.words.json \
  --curve learn/episodes/E2AL-058/curve.json --out public/e2al058/voice.mix.wav --preserve --music-gain ${E2AL_MUSIC_DB:-2.0} \
  --music public/e2al058/music.mp3 --mix-out public/e2al058/mix.wav --mix-lufs -14 --duration $DUR \
  --report learn/episodes/E2AL-058/voice-dynamics.json > /dev/null
ffmpeg -v error -y -i public/e2al058/mix.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/e2al058/mix.final.wav
echo "AUDIO V3 $DUR"

#!/bin/bash
# RAM Spain PnR Skip audio (from template/): music bed cine-10 (owned E2A library), the voice fit, voice-dynamics --preserve
# at -14 LUFS, then a -2 dBFS true-peak guard before AAC. No SFX, no bounce sounds.
set -e
mkdir -p /tmp/rs
for H in ${@:-A B C}; do
  P=/tmp/rs/props-$H.json
  python3 tactical/episodes/_gen-ramspain-skip.py --words tactical/episodes/ramspain/ramspain-$H.words.json --voice ramspain/voice-$H.wav --hook $H --out $P --fit tactical/episodes/ramspain/e2a-ramspain-skip-v1-hook$H.json > /tmp/rs/meta-$H.json
  DUR=$(python3 -c "import json;print(json.load(open('/tmp/rs/meta-$H.json'))['duration'])")
  EVS=$(python3 -c "import json;m=json.load(open('/tmp/rs/meta-$H.json'));e=m['events'];c=m['cuts'];print(','.join(str(round(x,2)) for x in [e['hook_fork'],c['ram'],c['spain'],e['decision'],e['readA_release'],e['readB_release']]))")
  END=$(python3 -c "import json;print(json.load(open('/tmp/rs/meta-$H.json'))['cuts']['iq'])")
  MATCH=public/rebound-iq/music-A.mp3; [ -f $MATCH ] || MATCH=../music/cinematic/cine-10.mp3
  python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-10.mp3 --offset 0 --voice public/ramspain/voice-$H.wav --duration $DUR \
    --events $EVS --end-card $END --match $MATCH --out public/ramspain/music-$H.mp3 --report tactical/episodes/ramspain/music-report-$H.json
  python3 scripts/voice-dynamics.py --voice public/ramspain/voice-$H.wav --words tactical/episodes/ramspain/ramspain-$H.words.json \
    --curve tactical/episodes/ramspain/curve-$H.json --out public/ramspain/voice-$H.mix.wav --preserve \
    --music public/ramspain/music-$H.mp3 --mix-out public/ramspain/mix-$H.wav --mix-lufs -14 --duration $DUR \
    --report tactical/episodes/ramspain/voice-dynamics-$H.json
  ffmpeg -v error -y -i public/ramspain/mix-$H.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/ramspain/mix-$H.final.wav
  echo "AUDIO $H $DUR"
done

#!/bin/bash
# Rebounding IQ V2 audio (from template/): music bed cine-09 (offset 0, track shorter than V1 -> same as V1), the V2
# voice fit, voice-dynamics --preserve at -14 LUFS, then a -2 dBFS true-peak guard before AAC (V1 lesson: AAC added
# ~1 dB of true peak). No SFX, no bounce sounds.
set -e
for H in ${@:-A B C}; do
  P=/tmp/reb2/props-$H.json
  python3 tactical/episodes/_gen-rebound-iq-v2.py --words tactical/episodes/rebound-iq-v2/rebound-iq-v2-$H.words.json --voice rebound-iq-v2/voice-$H.wav --hook $H --out $P --fit tactical/episodes/rebound-iq-v2/e2a-rebounding-iq-v2-hook$H.json > /tmp/reb2/meta-$H.json
  DUR=$(python3 -c "import json;print(json.load(open('/tmp/reb2/meta-$H.json'))['duration'])")
  EVS=$(python3 -c "import json;m=json.load(open('/tmp/reb2/meta-$H.json'));e=m['events'];c=m['cuts'];print(','.join(str(round(x,2)) for x in [e['stop'],c['rodman'],c['seal'],c['attack'],e['catch'],c['diff']]))")
  END=$(python3 -c "import json;print(json.load(open('/tmp/reb2/meta-$H.json'))['cuts']['iq'])")
  python3 - $H <<'PY'
import json,sys
H=sys.argv[1]
c=json.load(open('tactical/episodes/rebound-iq/curve-A.json'))
hook={'A':'STOP waiting for the miss.','B':'How did Dennis Rodman beat players taller than him?','C':"The rebound isn't won when you jump. It starts earlier."}[H]
c['lines'][0][0]=hook
json.dump(c,open(f'tactical/episodes/rebound-iq-v2/curve-{H}.json','w'),indent=1)
PY
  python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-09.mp3 --offset 0 --voice public/rebound-iq-v2/voice-$H.wav --duration $DUR \
    --events $EVS --end-card $END --match public/rebound-iq/music-A.mp3 --out public/rebound-iq-v2/music-$H.mp3 --report tactical/episodes/rebound-iq-v2/music-report-$H.json
  python3 scripts/voice-dynamics.py --voice public/rebound-iq-v2/voice-$H.wav --words tactical/episodes/rebound-iq-v2/rebound-iq-v2-$H.words.json \
    --curve tactical/episodes/rebound-iq-v2/curve-$H.json --out public/rebound-iq-v2/voice-$H.mix.wav --preserve \
    --music public/rebound-iq-v2/music-$H.mp3 --mix-out public/rebound-iq-v2/mix-$H.wav --mix-lufs -14 --duration $DUR \
    --report tactical/episodes/rebound-iq-v2/voice-dynamics-$H.json
  ffmpeg -v error -y -i public/rebound-iq-v2/mix-$H.wav -af "alimiter=limit=-2.0dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/rebound-iq-v2/mix-$H.final.wav
  echo "AUDIO $H $DUR"
done

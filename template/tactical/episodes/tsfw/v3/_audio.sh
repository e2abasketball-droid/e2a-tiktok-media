#!/bin/bash
# V3 audio per hook mode: music bed (cine-10, strongest hits on the read-3 reveal/finish) + synthetic SFX + voice-dynamics mix at -14 LUFS.
# Needs build/meta-{A,B,C}.json from _props.sh. Usage: _audio.sh [A B]
cd "$(dirname "$0")/../../../.."
V=tactical/episodes/tsfw/v3; B=$V/build; P=public/tsfw3
for m in ${@:-A B}; do
  read D EV END <<<$(python3 -c "
import json;m=json.load(open('$B/meta-$m.json'));s=m['sfx']
f=lambda k:[t for x,t in s if x==k]
ev=[f('screen')[0], f('screen')[2]]+f('reveal')+f('final')
print(m['duration'], ','.join('%.2f'%x for x in ev), m['cuts']['cta'])")
  python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-10.mp3 --voice $P/voice-$m.wav --duration $D --events $EV \
    --end-card $END --match public/tsfw/music-A.mp3 --out $P/music-bed-$m.wav --report $V/music-$m-report.json > /dev/null || exit 1
  python3 tactical/episodes/tsfw/v2/_sfx-tsfw2.py --meta $B/meta-$m.json --music $P/music-bed-$m.wav --out $P/music-$m.wav --report $V/sfx-$m-report.json > /dev/null || exit 1
  python3 scripts/voice-dynamics.py --voice $P/voice-$m.wav --words $V/tsfw3-$m.words.json --curve $V/voice-dynamics-$m.json \
    --out $P/voice-$m.dyn.wav --music $P/music-$m.wav --mix-out $P/mix-$m.wav --duration $D --preserve --mix-lufs -14 \
    --report $V/mix-$m-report.json > /dev/null || exit 1
  echo "$m D=$D events=$EV $(ffmpeg -hide_banner -nostats -i $P/mix-$m.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2 | tr -s ' ' | tr '\n' ' ')"
done

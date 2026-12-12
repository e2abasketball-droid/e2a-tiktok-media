#!/bin/bash
# V00 audio = the V3 chain (same take, cine-10 bed, synthesised SFX v2, voice-dynamics --preserve -14 LUFS), events re-read from
# the corrected edit (meta). No ball-bounce sound anywhere.
cd "$(dirname "$0")/../../../.."
V=tactical/episodes/tsfw/v00; B=$V/build; P=public/tsfw00
cp public/tsfw3/voice-A.wav $P/voice-A.wav
read D EV END <<<$(python3 -c "
import json;m=json.load(open('$B/meta-A.json'));s=m['sfx']
f=lambda k:[t for x,t in s if x==k]
ev=[f('screen')[0], f('screen')[2]]+f('reveal')+f('final')
print(m['duration'], ','.join('%.2f'%x for x in ev), m['cuts']['cta'])")
python3 scripts/tactical-music-bed.py --track ../music/cinematic/cine-10.mp3 --voice $P/voice-A.wav --duration $D --events $EV \
  --end-card $END --match public/tsfw/music-A.mp3 --out $P/music-bed-A.wav --report $V/music-A-report.json > /dev/null || exit 1
python3 tactical/episodes/tsfw/v2/_sfx-tsfw2.py --meta $B/meta-A.json --music $P/music-bed-A.wav --out $P/music-A.wav --report $V/sfx-A-report.json > /dev/null || exit 1
python3 scripts/voice-dynamics.py --voice $P/voice-A.wav --words tactical/episodes/tsfw/v3/tsfw3-A.words.json --curve $V/voice-dynamics-A.json \
  --out $P/voice-A.dyn.wav --music $P/music-A.wav --mix-out $P/mix-A.wav --duration $D --preserve --mix-lufs -14 \
  --report $V/mix-A-report.json > /dev/null || exit 1
echo "D=$D events=$EV $(ffmpeg -hide_banner -nostats -i $P/mix-A.wav -af ebur128=peak=true -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2 | tr -s ' ' | tr '\n' ' ')"

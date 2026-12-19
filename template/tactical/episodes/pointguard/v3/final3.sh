#!/usr/bin/env bash
# POINT GUARD V003 final: plates concat -> bundle public -> E2ACinematic (master + clean) -> mux H.264 ~20 Mbps + AAC 48 kHz 320k.
#   bash tactical/episodes/pointguard/v3/final3.sh   (after _render-pg3.sh plates into /tmp/pg3/pl and the audio mix)
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); T=$(cd "$H/../../../.." && pwd); W=/tmp/pg3
ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $W/plates.mp4
mkdir -p $W/bundle/public/pg3 && cp $W/plates.mp4 $W/bundle/public/pg3/plates.mp4
python3 $H/_gen-pg3-cinematic.py --out $W/props-master.json >/dev/null
python3 $H/_gen-pg3-cinematic.py --out $W/props-nosubs.json --nosubs >/dev/null
for v in master nosubs; do
  [[ -s $W/cine-$v.mp4 ]] && continue
  COMP=E2ACinematic bash $H/_render-pg3.sh $W/props-$v.json $W/cine-$v 0 1109 4
  ffmpeg -v error -y -f concat -safe 0 -i $W/cine-$v/list.txt -c copy $W/cine-$v.mp4
done
for v in master nosubs; do
  ffmpeg -v error -y -i $W/cine-$v.mp4 -i $W/audio/mix_master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -b:v 20M -maxrate 24M \
    -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -c:a aac -b:a 320k -ar 48000 -ac 2 \
    -movflags +faststart -shortest $W/final-$v.mp4
done
echo done

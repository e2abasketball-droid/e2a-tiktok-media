#!/usr/bin/env bash
# THE LAST MAN V003 = V002 with ONE fix: the white rings no longer blink (owner 20 Dec 18:03Z).
# Cause: overlays were keyed by their index among the LIVE items; when a ring started, its slot had held a route group and
# react-three-fiber reused those meshes, so in 3 of the 4 browser tabs (--concurrency=4) the ring had an empty geometry.
# Fix = engine opt-in episode.stableOvKeys (key = index in shot.ov3), set by _gen-lm2-plates.py --stable-keys.
# Everything else is V002 byte-for-byte: same plates spec, same cinematic props, same audio mix file, same encoder.
#   python3 _gen-lm2-plates.py --look2 --stable-keys --out /tmp/lm3/plates.json
#   BUNDLE=/tmp/lm3/bundle COMP=Tactical3D bash ../_render-lm.sh /tmp/lm3/plates.json /tmp/lm3/pl 0 1373 4
#   bash final-lm3.sh   (needs /tmp/lm2/props-{master,clean}.json and /tmp/lm2/audio/mix_master.wav from final-lm2.sh)
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); W=/tmp/lm3; V2=/tmp/lm2; B=${BUNDLE:-/tmp/lm3/bundle}
[[ -s $W/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $W/pl/list.txt -c copy $W/plates.mp4
mkdir -p $B/public/lm2 && cp $W/plates.mp4 $B/public/lm2/plates.mp4
for v in master clean; do
  cp $V2/props-$v.json $W/props-$v.json
  [[ -s $W/cine-$v.mp4 ]] && continue
  n=$(python3 -c "import json;print(round(json.load(open('$W/props-$v.json'))['duration']*30)-1)")
  BUNDLE=$B COMP=E2ACinematic bash $H/../_render-lm.sh $W/props-$v.json $W/cine-$v 0 $n 4
  ffmpeg -v error -y -f concat -safe 0 -i $W/cine-$v/list.txt -c copy $W/cine-$v.mp4
done
ENC="-c:v libx264 -preset slow -b:v 20M -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30 -fps_mode cfr -c:a aac -b:a 320k -ar 48000 -ac 2 -movflags +faststart -shortest"
for v in master clean; do
  ffmpeg -v error -y -i $W/cine-$v.mp4 -i $V2/audio/mix_master.wav -map 0:v -map 1:a $ENC $W/final-$v.mp4
done
echo done

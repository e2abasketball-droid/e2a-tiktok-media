#!/bin/bash
# from template/: muted render of one hook variant in <=300-frame chunks (one render at a time), concat FILTER, mux the
# final mix. Usage: bash tactical/episodes/ramspain/_render.sh A /tmp/rs/out
set -e
H=$1; OUT=${2:-/tmp/rs2/out}; mkdir -p $OUT/chunks-$H
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
P=/tmp/rs2/v2-$H.json
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('/tmp/rs2/meta-v2$H.json'))['duration']*30))")
i=0; LIST=""
for s in $(seq 0 300 $((N-1))); do
  e=$((s+299)); [ $e -ge $N ] && e=$((N-1))
  f=$OUT/chunks-$H/c$i.mp4
  [ -s $f ] || npx remotion render src/index.ts Tactical3D $f --props=$P --frames=$s-$e --gl=swangle --browser-executable=$HS \
     --concurrency=4 --timeout=240000 --muted --crf=16 2>&1 | tail -1
  LIST="$LIST -i $f"; i=$((i+1))
done
F=""; for k in $(seq 0 $((i-1))); do F="$F[$k:v]"; done
ffmpeg -v error -y $LIST -i public/ramspain/mix-$H.final.wav -filter_complex "${F}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
  -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $OUT/E2A_Ram_Spain_PNR_Skip_v2_hook$H.mp4
echo DONE $OUT/E2A_Ram_Spain_PNR_Skip_v2_hook$H.mp4

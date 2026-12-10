#!/bin/bash
# ZONE BREAKER render (run from template/): _render-zb212.sh a|b|c [maxframes]
#   full -> /tmp/zb/out/zb212-<v>-master.mp4 (video + the version's mix.final.wav); maxframes -> silent preview of the first N frames
# 400-frame chunks, ONE render at a time, concat FILTER (never -c copy).
set -e
v=$1; MAXF=${2:-0}; HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/zb/out; tag=$v; [ "$MAXF" != 0 ] && tag=$v-p$MAXF; mkdir -p $O/ch-$tag
python3 tactical/episodes/zb212/_gen-zb212-$v.py ${NOSUBS:+--nosubs} --out $O/props-$tag.json --req-out $O/req-$tag.json > $O/meta-$tag.json
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$O/meta-$tag.json'))['duration']*30))")
[ "$MAXF" != 0 ] && N=$MAXF
i=0; list=""
for ((a=0; a<N; a+=400)); do
  b=$((a+399)); [ $b -ge $N ] && b=$((N-1))
  f=$O/ch-$tag/c$i.mp4
  if [ ! -s $f ]; then
    npx remotion render Tactical3D $f --props=$O/props-$tag.json --frames=$a-$b --gl=swangle --browser-executable=$HS \
      --concurrency=${CONC:-4} --timeout=240000 --log=error
  fi
  list="$list -i $f"; i=$((i+1))
done
fc=""; for ((k=0;k<i;k++)); do fc="$fc[$k:v]"; done
if [ "$MAXF" = 0 ]; then
  ffmpeg -v error -y $list -i public/zb212/$v/mix.final.wav -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $O/zb212-$v-master.mp4
  ffprobe -v error -show_entries format=duration -of csv=p=0 $O/zb212-$v-master.mp4
else
  ffmpeg -v error -y $list -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
    -movflags +faststart $O/zb212-$tag-preview.mp4
fi

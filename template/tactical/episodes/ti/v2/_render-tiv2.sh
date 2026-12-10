#!/bin/bash
# Triple Impact V2 render (run from template/): _render-tiv2.sh a|b|c -> /tmp/tiv2/out/tiv2-<v>-master.mp4
# 400-frame chunks, ONE render at a time, concat FILTER; audio = the version's continuous V2 mix (one global track).
set -e
v=$1; HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/tiv2/out; mkdir -p $O/ch-$v
python3 tactical/episodes/ti/v2/_gen-tiv2-$v.py --out $O/props-$v.json --req-out $O/req-$v.json > $O/meta-$v.json
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$O/meta-$v.json'))['duration']*30))")
i=0; list=""
for ((a=0; a<N; a+=400)); do
  b=$((a+399)); [ $b -ge $N ] && b=$((N-1))
  f=$O/ch-$v/c$i.mp4
  if [ ! -s $f ]; then
    npx remotion render Tactical3D $f --props=$O/props-$v.json --frames=$a-$b --gl=swangle --browser-executable=$HS \
      --concurrency=${CONC:-4} --timeout=240000 --log=error
  fi
  list="$list -i $f"; i=$((i+1))
done
fc=""; for ((k=0;k<i;k++)); do fc="$fc[$k:v]"; done
ffmpeg -v error -y $list -i public/ti/v2/$v/mix.final.wav -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $O/tiv2-$v-master.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $O/tiv2-$v-master.mp4

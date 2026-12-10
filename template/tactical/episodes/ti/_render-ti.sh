#!/bin/bash
# render one Triple Impact version (run from template/): _render-ti.sh a|b|c  -> /tmp/ti/out/ti-<v>-master.mp4
# chunks of 400 frames, ONE render at a time, concat with the concat FILTER (not -c copy), audio = the version's mix.
set -e
v=$1; HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
mkdir -p /tmp/ti/out/ch-$v
python3 tactical/episodes/_gen-ti-$v.py --out /tmp/ti/props-$v.json --voice ti/$v/mix.final.wav > /tmp/ti/meta-$v.json
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('/tmp/ti/meta-$v.json'))['duration']*30))")
i=0; list=""
for ((a=0; a<N; a+=400)); do
  b=$((a+399)); [ $b -ge $N ] && b=$((N-1))
  f=/tmp/ti/out/ch-$v/c$i.mp4
  if [ ! -s $f ]; then
    npx remotion render Tactical3D $f --props=/tmp/ti/props-$v.json --frames=$a-$b --gl=swangle --browser-executable=$HS \
      --concurrency=${CONC:-4} --timeout=240000 --log=error
  fi
  list="$list -i $f"; i=$((i+1))
done
fc=""; for ((k=0;k<i;k++)); do fc="$fc[$k:v]"; done
ffmpeg -v error -y $list -i public/ti/$v/mix.final.wav -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest /tmp/ti/out/ti-$v-master.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/ti/out/ti-$v-master.mp4

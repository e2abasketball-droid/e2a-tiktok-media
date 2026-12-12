#!/bin/bash
# BOX SCREEN THE SCREENER V3 TRIAL ("Guess who scores?") render (run from template/)
# -> /tmp/bsts3/trial/out/E2A_Box_Screen_The_Screener_V3_TRIAL_9x16.mp4 ; 400-frame chunks, ONE render at a time, concat FILTER.
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/bsts3/trial/out; mkdir -p $O/ch
python3 tactical/episodes/bsts/v3/trial/_gen-bsts-v3-trial.py --out $O/props.json > $O/meta.json
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$O/meta.json'))['duration']*30))")
i=0; list=""
for ((a=0; a<N; a+=400)); do
  b=$((a+399)); [ $b -ge $N ] && b=$((N-1))
  f=$O/ch/c$i.mp4
  [ -s $f ] || npx remotion render Tactical3D $f --props=$O/props.json --frames=$a-$b --gl=swangle --browser-executable=$HS \
      --concurrency=${CONC:-4} --timeout=240000 --log=error
  list="$list -i $f"; i=$((i+1))
done
fc=""; for ((k=0;k<i;k++)); do fc="$fc[$k:v]"; done
ffmpeg -v error -y $list -i public/bsts/v3/trial/mix.final.wav -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $O/E2A_Box_Screen_The_Screener_V3_TRIAL_9x16.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $O/E2A_Box_Screen_The_Screener_V3_TRIAL_9x16.mp4
echo RENDER_DONE

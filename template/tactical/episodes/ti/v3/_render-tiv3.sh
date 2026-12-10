#!/bin/bash
# Triple Impact V3 B render (run from template/): _render-tiv3.sh [A|B] [maxframes]
#   A (default) -> /tmp/tiv3/out/tiv3-b-master.mp4 (full edit, global V3 mix)
#   B -> hook B visual preview (first maxframes frames, silent: no Hook B voice was generated)
# 400-frame chunks, ONE render at a time, concat FILTER; audio = the continuous V3 mix (one global track).
set -e
h=${1:-A}; MAXF=${2:-0}; HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/tiv3/out; tag=b-hook$h; [ "$h" = A ] && [ "$MAXF" = 0 ] && tag=b; mkdir -p $O/ch-$tag
python3 tactical/episodes/ti/v3/_gen-tiv3-b.py --hook $h ${NOSUBS:+--nosubs} --out $O/props-$tag.json --req-out $O/req-$tag.json > $O/meta-$tag.json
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
if [ "$tag" = b ]; then
  ffmpeg -v error -y $list -i public/ti/v3/b/mix.final.wav -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -map $i:a \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $O/tiv3-b-master.mp4
  ffprobe -v error -show_entries format=duration -of csv=p=0 $O/tiv3-b-master.mp4
else
  ffmpeg -v error -y $list -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 \
    -movflags +faststart $O/tiv3-$tag-preview.mp4
fi

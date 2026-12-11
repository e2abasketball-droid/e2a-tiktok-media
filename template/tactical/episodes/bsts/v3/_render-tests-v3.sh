#!/bin/bash
# V3 technical previews (run from template/): _render-tests-v3.sh 1 2 ...  -> /tmp/bsts3/tests/TEST0N.mp4 (silent, no graphics)
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/bsts3/tests; mkdir -p $O
[ -f public/bsts/v2/silence.wav ] || ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=stereo -t 60 public/bsts/v2/silence.wav
for n in "$@"; do
  python3 tactical/episodes/bsts/v3/_gen-bsts-v3-tests.py --test $n --out $O/t$n.json > $O/m$n.json
  N=$(python3 -c "import json;print(json.load(open('$O/m$n.json'))['frames'])")
  npx remotion render Tactical3D $O/raw$n.mp4 --props=$O/t$n.json --frames=0-$((N-1)) --gl=swangle --browser-executable=$HS --concurrency=4 --timeout=240000 --log=error
  ffmpeg -v error -y -i $O/raw$n.mp4 -an -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart $O/TEST0$n.mp4
  echo "done $n $(date -u +%T)"
done

#!/bin/bash
# V00 render (one at a time). Usage: _render.sh [extra remotion args]  -> build/video-A.mp4 + build/master-nocta-A.mp4
cd "$(dirname "$0")/../../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/tsfw/v00/build
npx remotion render src/index.ts Tactical3DV2 $B/video-A.mp4 --props=$B/props-A.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 "$@" > $B/render-A.log 2>&1
echo "render exit $?"
ffmpeg -v error -y -i $B/video-A.mp4 -i public/tsfw00/mix-A.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/master-nocta-A.mp4
echo "mux exit $?"

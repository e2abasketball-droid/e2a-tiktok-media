#!/bin/bash
# Destroy the 2-3 zone V1 master render, ONE AT A TIME. Usage: _render-master.sh A [extra remotion args]
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
M=${1:-A}; shift; B=tactical/episodes/bsdive23/build
npx remotion render src/index.ts Tactical3DV2 $B/video-$M.mp4 --props=$B/props-$M.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 "$@" > $B/render-$M.log 2>&1
echo "render exit $?"
ffmpeg -v error -y -i $B/video-$M.mp4 -i public/bsdive23/mix-$M.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/master-nocta-$M.mp4
echo "mux exit $?"

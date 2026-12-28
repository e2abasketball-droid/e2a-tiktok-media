#!/bin/bash
# Cylinder Principle V1 renders, ONE AT A TIME: master (hook A) then trial base (hook B, same voice take)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/cylinder; B=$Z/build
for M in ${MODES:-A B}; do
  npx remotion render src/index.ts Tactical3DV2 $B/video-$M.mp4 --props=$B/props-$M.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-$M.log 2>&1
  echo "render $M exit $?"
  ffmpeg -v error -y -i $B/video-$M.mp4 -i public/cylinder/mix-$M.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
    -c:a aac -b:a 256k -ar 48000 -shortest $B/nocta-$M.mp4
  echo "mux $M exit $?"
done
echo ALLDONE
# diagnostics (silent, half resolution) after the masters
npx remotion render src/index.ts Tactical3DV2 $B/diagnostics.mp4 --props=$B/props-diag.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=26 --scale=0.5 > $B/render-diag.log 2>&1
echo "diag exit $?"
echo DIAGDONE

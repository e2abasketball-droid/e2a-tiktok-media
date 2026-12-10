#!/bin/bash
# V6 renders, ONE AT A TIME: 3 diagnostics, then the master (hook A), then hook B's opening only (A/B comparison), then mux
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone32v6; B=$Z/build
bash $Z/_render-diag.sh
npx remotion render src/index.ts Tactical3DV2 $B/video-A.mp4 --props=$B/props-A.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-A.log 2>&1
echo "render A exit $?"
ffmpeg -v error -y -i $B/video-A.mp4 -i public/zone32v6/mix-A.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.85:attack=2:release=40:level=disabled" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/e2a-beat-32-zone-v6-master.mp4
echo "mux A exit $?"
npx remotion render src/index.ts Tactical3DV2 $B/hookB-open.mp4 --props=$B/props-B.json --frames=0-131 --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-B.log 2>&1
echo "render hookB exit $?"

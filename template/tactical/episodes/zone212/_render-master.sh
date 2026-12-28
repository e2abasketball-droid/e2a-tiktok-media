#!/bin/bash
# 2-1-2 renders, ONE AT A TIME (never in parallel). usage: _render-master.sh A|B|C
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212; B=$Z/build; H=${1:-A}
NAME=e2a-how-to-beat-212-zone-v1-$([ "$H" = A ] && echo master || echo hook$H)
npx remotion render src/index.ts Tactical3DV2 $B/video-$H.mp4 --props=$B/props-$H.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-$H.log 2>&1
echo "render $H exit $?"
ffmpeg -v error -y -i $B/video-$H.mp4 -i public/zone212/mix-$H.wav -map 0:v -map 1:a -c:v copy -af "alimiter=limit=0.85:attack=2:release=40:level=disabled" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/$NAME.mp4
echo "mux $H exit $?"

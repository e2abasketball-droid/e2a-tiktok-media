#!/bin/bash
# 2-1-2 DEFENSE V2 master render (same V1 mix: one Nathaniel take, cine-09 bed), ONE AT A TIME (never in parallel): waits for any diagnostic render to finish first
cd "$(dirname "$0")/../../.."
while pgrep -f "_render-diag.sh" >/dev/null; do sleep 20; done
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212def2; B=$Z/build; NAME=e2a-how-to-defend-212-zone-v2-master
npx remotion render src/index.ts Tactical3DV2 $B/video-A.mp4 --props=$B/props-A.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-A.log 2>&1
echo "render exit $?"
ffmpeg -v error -y -i $B/video-A.mp4 -i public/zone212def/mix-A.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/$NAME.mp4
echo "mux exit $?"

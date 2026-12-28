#!/bin/bash
# HORNS defensive reads master render, ONE AT A TIME (muted render + mux of the -14 LUFS mix). Usage: _render-master.sh [remotion args]
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/hornsdr/build
npx remotion render src/index.ts Tactical3DV2 $B/video-A.mp4 --props=$B/props-A.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=18 "$@" > $B/render-A.log 2>&1
echo "render exit $?"
ffmpeg -v error -y -i $B/video-A.mp4 -i public/hornsdr/mix-A.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $B/e2a-horns-defensive-reads-v1-social.mp4
echo "mux exit $?"

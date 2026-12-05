#!/bin/bash
# full-length render of one hook (B or C) in <=300-frame chunks, then mux with its -14 LUFS mix:  _render-hook.sh B
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
H=${1:?hook}; Z=tactical/episodes/zone212rot2; B=$Z/build
TOTAL=$(npx remotion compositions src/index.ts --props=$B/props-$H.json --browser-executable=$CH 2>/dev/null | awk '/Tactical3DV2/{print $4}')
: > $B/parts-$H.txt; s=0; i=0
while [ $s -lt $TOTAL ]; do e=$((s+299)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  npx remotion render src/index.ts Tactical3DV2 $B/part$H-$i.mp4 --props=$B/props-$H.json --muted --gl=swangle --browser-executable=$CH \
    --concurrency=2 --timeout=240000 --crf=16 --frames=$s-$e >> $B/render-$H.log 2>&1
  echo "$(date +%T) part$H-$i exit $?" >> $B/status.txt; echo "file part$H-$i.mp4" >> $B/parts-$H.txt; s=$((e+1)); i=$((i+1)); done
ffmpeg -v error -y -f concat -safe 0 -i $B/parts-$H.txt -c copy $B/video-$H.mp4
ffmpeg -v error -y -i $B/video-$H.mp4 -i public/zone212rot2/mix-$H.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" -c:a aac -b:a 256k -ar 48000 -shortest \
  $B/E2A_212_Zone_Defense_Rotations_v2_hook$H.mp4
echo "$(date +%T) HOOK $H DONE" >> $B/status.txt

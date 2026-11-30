#!/bin/bash
# re-renders only the close segment (camera lowered so the titles clear the backboard) and splices it, M then S, sequentially
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/zone32iq/build
for spec in "M 777 947 master" "S 477 629 short"; do
  set -- $spec; m=$1; a=$2; b=$3; name=$4
  npx remotion render src/index.ts Tactical3DV2 $B/close-$m.mp4 --props=$B/props-$m.json --frames=$a-$b --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-close-$m.log 2>&1
  echo "close $m exit $?"
  ffmpeg -v error -y -i $B/video-$m.mp4 -i $B/close-$m.mp4 -filter_complex "[0:v]trim=end_frame=$a,setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0[v]" \
    -map "[v]" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -r 30 $B/video-$m-fix.mp4
  echo "splice $m exit $?"
done

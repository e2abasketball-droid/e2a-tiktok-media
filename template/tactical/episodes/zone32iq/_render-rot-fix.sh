#!/bin/bash
# re-renders the rotation segment (HELP ROTATION label now from 0.3 m of commit) and splices base + rot + close, M then S, sequentially
cd "$(dirname "$0")/../../.."
W=/tmp/claude-0/-home-user/fa140dcc-ebbd-56c1-a528-30b091c62198/tasks/bf11j6y3e.output
while [ "$(grep -c splice "$W" 2>/dev/null)" -lt 2 ]; do sleep 15; done
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/zone32iq/build
for spec in "M 300 555 777" "S 222 402 477"; do
  set -- $spec; m=$1; a=$2; b=$3; c=$4
  npx remotion render src/index.ts Tactical3DV2 $B/rot-$m.mp4 --props=$B/props-$m.json --frames=$a-$b --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-rot-$m.log 2>&1
  echo "rot $m exit $?"
  ffmpeg -v error -y -i $B/video-$m.mp4 -i $B/rot-$m.mp4 -i $B/close-$m.mp4 -filter_complex \
    "[0:v]trim=end_frame=$a,setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];[0:v]trim=start_frame=$((b+1)):end_frame=$c,setpts=PTS-STARTPTS[v2];[2:v]setpts=PTS-STARTPTS[v3];[v0][v1][v2][v3]concat=n=4:v=1:a=0[v]" \
    -map "[v]" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -r 30 $B/video-$m-fix.mp4
  echo "splice $m exit $?"
done

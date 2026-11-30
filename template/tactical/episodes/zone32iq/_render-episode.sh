#!/bin/bash
# renders master then short, one at a time (waits for the diagnostics render to finish first), then muxes the -14 mixes
cd "$(dirname "$0")/../../.."
W=/tmp/claude-0/-home-user/fa140dcc-ebbd-56c1-a528-30b091c62198/tasks/bf1ebsdij.output
while [ "$(grep -c exit "$W" 2>/dev/null)" -lt 5 ]; do sleep 20; done
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/zone32iq/build
for m in M S; do
  npx remotion render src/index.ts Tactical3DV2 $B/video-$m.mp4 --props=$B/props-$m.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-$m.log 2>&1
  echo "render $m exit $?"
  name=$([ $m = M ] && echo master || echo short)
  ffmpeg -v error -y -i $B/video-$m.mp4 -i public/zone32iq/mix-$m.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest $B/e2a-beat-32-zone-v5-$name.mp4
  echo "mux $m exit $?"
done

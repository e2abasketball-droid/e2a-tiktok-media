#!/bin/bash
# Full V4 renders with the alternative hooks (owner 1 Dec 00:40 Madrid): props-B (hook "A 2-1-2 zone looks solid") = main Reel,
# props-C (hook "Struggling against a 2-1-2 zone?") = IG trial. One render at a time. Same take, 0 credits.
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212v4; B=$Z/build
for m in B C; do
  npx remotion render src/index.ts Tactical3DV2 $B/video-$m.mp4 --props=$B/props-$m.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-$m.log 2>&1
  echo "render $m exit $?"
  ffmpeg -v error -y -i $B/video-$m.mp4 -i public/zone212v4/mix-$m.wav -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
    -c:a aac -b:a 256k -ar 48000 -shortest $B/e2a-how-to-beat-212-zone-v4-hook$m-nocta.mp4
  echo "mux $m exit $?"
done

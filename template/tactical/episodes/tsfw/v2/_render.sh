#!/bin/bash
# Two Screens V2 render, ONE AT A TIME. Usage: _render.sh A|B|C [props-suffix] [extra remotion args]
#   _render.sh A            -> build/video-A.mp4 + build/master-nocta-A.mp4 (mixed audio, oversampled limiter)
#   _render.sh B hook       -> uses build/props-B-hook.json (hook preview) -> build/video-B-hook.mp4 / preview-B.mp4
cd "$(dirname "$0")/../../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
M=${1:-A}; S=${2:-}; shift; [ -n "$S" ] && shift
B=tactical/episodes/tsfw/v2/build; N=$M${S:+-$S}
npx remotion render src/index.ts Tactical3DV2 $B/video-$N.mp4 --props=$B/props-$N.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 "$@" > $B/render-$N.log 2>&1
echo "render exit $?"
OUT=$B/master-nocta-$N.mp4; [ "$S" = hook ] && OUT=$B/preview-$M.mp4
ffmpeg -v error -y -i $B/video-$N.mp4 -i public/tsfw2/mix-$M.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest $OUT
echo "mux exit $? -> $OUT"

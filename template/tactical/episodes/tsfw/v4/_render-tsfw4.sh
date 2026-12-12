#!/bin/bash
# Two Screens V01-V03 render (ONE at a time): bash tactical/episodes/tsfw/v4/_render-tsfw4.sh 01|02|03 [extra remotion args]
# -> tactical/episodes/tsfw/v4/build/video-v{v}.mp4 (muted) + master-v{v}.mp4 (mix.final.wav from _audio-tsfw4.sh, -14 LUFS)
cd "$(dirname "$0")/../../../.."
v=$1; shift
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/tsfw/v4/build; mkdir -p $B
python3 tactical/episodes/_gen-tsfw4.py --v $v --out $B/props-v$v.json > $B/meta-v$v.json
npx remotion render src/index.ts Tactical3DV2 $B/video-v$v.mp4 --props=$B/props-v$v.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 "$@" > $B/render-v$v.log 2>&1
echo "render exit $?"
ffmpeg -v error -y -i $B/video-v$v.mp4 -i public/tsfw4/v$v/mix.final.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/master-v$v.mp4
echo "mux exit $?"

#!/bin/bash
# TRIAL Reel (hook C) without re-rendering the body: the body timings of A and C are identical (one take, same gaps),
# so render ONLY C's open shot and splice A's body frames after it. Then mix C (same take), CTA, trial-variant mods.
set -euo pipefail
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
B=tactical/episodes/dpin/build
EX=24   # render 24 body frames from C too: A's hook subtitle is still fading out in A's first body frames
CA=$(python3 -c "import json;print(round(json.load(open('$B/meta-A.json'))['cuts']['boom']*30))")
CC=$(python3 -c "import json;print(round(json.load(open('$B/meta-C.json'))['cuts']['boom']*30))")
npx remotion render src/index.ts Tactical3DV2 $B/hook-C.mp4 --props=$B/props-C.json --muted --gl=swangle --frames=0-$((CC+EX-1)) \
  --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=16 > $B/render-hookC.log 2>&1
ffmpeg -v error -y -i $B/hook-C.mp4 -i $B/video-A.mp4 -filter_complex \
  "[1:v]trim=start_frame=$((CA+EX)),setpts=PTS-STARTPTS[b];[0:v][b]concat=n=2:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -r 30 $B/video-C.mp4
ffmpeg -v error -y -i $B/video-C.mp4 -i public/dpin/mix-C.wav -map 0:v -map 1:a -c:v copy \
  -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" \
  -c:a aac -b:a 256k -ar 48000 -shortest $B/master-nocta-C.mp4
echo "trial splice ok: hook frames $CC + A body from frame $CA"

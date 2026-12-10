#!/bin/bash
# E2AL-059 finish (from template/): concat the muted chunks (stream copy) + the final mix (AAC 320k), faststart.
# Audio: +1.6 dB then a 4x-oversampled limiter at -3.1 dBFS, because AAC overshoot took the -1.7 dBTP wav to -0.7 dBTP.
# Result: see QC report.
#   bash learn/episodes/E2AL-059/_finish.sh OUT.mp4 [W=/tmp/e2al59/chunks]
set -e
W=${W:-/tmp/e2al59/chunks}; OUT=$1
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i public/e2al059/mix.final.wav -map 0:v -map 1:a -c:v copy \
  -af 'volume=1.6dB,aresample=192000,alimiter=limit=0.70:attack=0.5:release=40:level=disabled,aresample=48000' -c:a aac -b:a 320k \
  -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"

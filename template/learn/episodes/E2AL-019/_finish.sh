#!/bin/bash
# E2AL-019 finish (from template/): concat the muted chunks (stream copy) + the final mix (AAC 320k), faststart.
#   bash learn/episodes/E2AL-019/_finish.sh OUT.mp4 [W=/tmp/e2al19/chunks]
set -e
W=${W:-/tmp/e2al19/chunks}; OUT=$1
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i public/e2al019/mix.final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k \
  -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"

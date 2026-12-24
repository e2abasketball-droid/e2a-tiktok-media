#!/bin/bash
# E2AL-026 V2 finish (from template/): concat the muted chunks (stream copy) + the final mix, NO -shortest (it can drop the
# last frames). V1's chain (+0.9 dB, limiter 0.70) gave AAC overshoot spikes to 0 dBTP on the V2 mix (34 s, 219 s, 264 s);
# +2.6 dB then a 4x-oversampled limiter at 0.66 measures -14.6 LUFS, TP -2.6 dBTP, LRA 4.9 (mix 5.2) after AAC 320k.
#   bash learn/episodes/E2AL-026/_finish_v2.sh OUT.mp4 [W=/tmp/e2al26v2/chunks]
set -e
W=${W:-/tmp/e2al26v2/chunks}; OUT=$1
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -i public/e2al026/mix.final.wav \
  -af 'volume=2.6dB,aresample=192000,alimiter=limit=0.66:attack=0.5:release=40:level=disabled,aresample=48000' -c:a aac -b:a 320k /tmp/e2al26-v2-audio.m4a
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i /tmp/e2al26-v2-audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"

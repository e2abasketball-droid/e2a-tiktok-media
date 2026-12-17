#!/bin/bash
# E2AL-006 finalize (from template/): concat the muted chunks (stream copy) + mux the final mix (AAC 320k), then QC.
#   bash learn/episodes/E2AL-006/_finalize.sh [W=/tmp/e2al6/chunks] [OUT=/tmp/e2al6/master.mp4]
set -e
W=${W:-/tmp/e2al6/chunks}; OUT=${OUT:-/tmp/e2al6/master.mp4}
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/;s/$/'/" > $W/list.txt
ffmpeg -y -v error -f concat -safe 0 -i $W/list.txt -i public/e2al006/mix.final.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart $OUT
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact $OUT

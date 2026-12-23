#!/usr/bin/env bash
# Concat the rendered chunks and mux the chosen Music Director mix (no re-encode of the video, AAC 320k).
#   bash tactical/episodes/elevcurry/_final-elevcurry.sh WORKDIR MIX.wav OUT.mp4
set -euo pipefail
W=$1; MIX=$2; OUT=$3
ffmpeg -v error -y -f concat -safe 0 -i "$W/list.txt" -c copy "$W/video.mp4"
ffmpeg -v error -y -i "$W/video.mp4" -i "$MIX" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3

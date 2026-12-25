#!/bin/bash
# E2AL-051 finish (from template/): concat the muted chunks (stream copy) + the final mix (AAC 320k), faststart.
# Audio: +0.4 dB (the AAC encode loses ~0.5 LU) then a 4x-oversampled limiter at -3.1 dBFS against AAC overshoot; the mix is
# padded with silence to the full video length (the end card lasts 0.3 s past the voice tail), so nothing is cut.
#   bash learn/episodes/E2AL-051/_finish.sh OUT.mp4 [W=/tmp/e2al51/chunks]
set -e
W=${W:-/tmp/e2al51/chunks}; OUT=$1
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i public/e2al051/mix.final.wav -map 0:v -map 1:a -c:v copy \
  -af 'volume=0.4dB,apad,aresample=192000,alimiter=limit=0.70:attack=0.5:release=40:level=disabled,aresample=48000' -c:a aac -b:a 320k \
  -t $(python3 -c "import json;print(json.load(open('learn/episodes/E2AL-051/e2al051.meta.json'))['duration'])") -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"
# Remotion chunks come out as yuvj420p (full range); convert to limited-range BT.709 yuv420p (standard for players and
# YouTube), same look (mean abs diff ~1.8/255), audio copied:
ffmpeg -v error -y -i "$OUT" -map 0 -c:a copy -vf "scale=in_range=pc:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 16 \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "${OUT%.mp4}.tv.mp4" && mv "${OUT%.mp4}.tv.mp4" "$OUT"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "$OUT"

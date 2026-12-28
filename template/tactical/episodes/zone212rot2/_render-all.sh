#!/bin/bash
# 2-1-2 ROTATIONS V2: hook previews (4 s) and/or master A in chunks of <=300 frames, ONE render at a time; mux with the -14 LUFS mix
#   _render-all.sh previews | master | all
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212rot2; B=$Z/build; WHAT=${1:-all}
R() { npx remotion render src/index.ts Tactical3DV2 "$1" --props="$2" --muted --gl=swangle --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=${CRF:-16} ${3:-} >> $B/render.log 2>&1; echo "$(date +%T) $1 exit $?" >> $B/status.txt; }
MUX() { ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -af "aresample=192000,alimiter=limit=0.80:attack=1:release=40:level=disabled,aresample=48000" -c:a aac -b:a 256k -ar 48000 -shortest "$3"; }
if [ "$WHAT" != master ]; then
for H in A:OnePass B:StopWatching C:FiveAsOne; do h=${H%%:*}; n=${H##*:}
  R $B/prev-$h.mp4 $B/props-$h-preview.json && MUX $B/prev-$h.mp4 public/zone212rot2/mix-$h.wav $B/E2A_212_V2_Hook_$n.mp4
done; fi
[ "$WHAT" = previews ] && exit 0
TOTAL=$(npx remotion compositions src/index.ts --props=$B/props-A.json --browser-executable=$CH 2>/dev/null | awk '/Tactical3DV2/{print $4}')
echo "frames $TOTAL" >> $B/status.txt
: > $B/parts.txt; s=0; i=0
while [ $s -lt $TOTAL ]; do e=$((s+299)); [ $e -ge $TOTAL ] && e=$((TOTAL-1))
  R $B/part-$i.mp4 $B/props-A.json "--frames=$s-$e"; echo "file part-$i.mp4" >> $B/parts.txt; s=$((e+1)); i=$((i+1)); done
ffmpeg -v error -y -f concat -safe 0 -i $B/parts.txt -c copy $B/video-A.mp4
MUX $B/video-A.mp4 public/zone212rot2/mix-A.wav $B/E2A_212_Zone_Defense_Rotations_v2_master.mp4
echo "$(date +%T) MASTER DONE" >> $B/status.txt

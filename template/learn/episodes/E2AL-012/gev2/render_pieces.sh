#!/bin/bash
# E2AL-012 on the new engine, whole film in pieces (the exporter runs out of heap on the 79-shot edit in one go).
# Pieces = groups of N consecutive shots: each piece is frame-exact (bridge slots start on round(at*fps)), so the
# pieces concatenated = the whole film. Resumable: a finished piece (video.mp4.report.json) is skipped; run again after a stop.
#   bash template/learn/episodes/E2AL-012/gev2/render_pieces.sh <mix.wav> [anim dir] [work dir]
set -e
REPO=$(cd "$(dirname "$0")/../../../../.." && pwd)
MIX=${1:?mix wav}; ANIM=${2:-/tmp/e2al12/anim3}; W=${3:-/tmp/e2al12/p}; N=${N:-8}
P=$REPO/template/learn/episodes/E2AL-012/e2al012.props.json
mkdir -p "$W"
mapfile -t IDS < <(python3 -c "import json;[print(s['id']) for s in json.load(open('$P'))['episode']['shots']]")
k=0
for ((i=0; i<${#IDS[@]}; i+=N)); do
  d=$W/$(printf %02d $k); k=$((k+1))
  list=$(IFS=,; echo "${IDS[*]:i:N}")
  if [ -s "$d/video.mp4.report.json" ]; then echo "piece $d done"; continue; fi
  OMP_NUM_THREADS=1 python3 "$REPO/tools/gev2/learn/bridge.py" "$P" --out "$d" --mix "$MIX" --anim "$ANIM" --no-bodies --shots "$list" > "$d.bridge.log" 2>&1
  for try in 1 2 3; do
    bash "$d/run.sh" > "$d.render.log" 2>&1 && break || echo "piece $d try $try failed: $(tail -1 "$d.render.log")"
  done
  [ -s "$d/video.mp4.report.json" ] || { echo "piece $d FAILED"; exit 1; }
  echo "piece $d done $(date -u +%T)"
done
ls "$W"/*/video.mp4 | sed "s/^/file '/;s/$/'/" > "$W/list.txt"
ffmpeg -y -v error -f concat -safe 0 -i "$W/list.txt" -i "$MIX" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest "$W/E2AL-012_master_gev2.mp4"
echo "MASTER $W/E2AL-012_master_gev2.mp4"

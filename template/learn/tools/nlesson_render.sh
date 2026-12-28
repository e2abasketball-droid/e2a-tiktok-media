#!/bin/bash
# E2A Learn new lessons (V005): resumable chunked render (from template/), one shared bundle, each chunk under
# flock /tmp/e2a_render.lock (shared machine rule: <= 20 min per lock hold, --concurrency <= 2), muted 1080p chunks,
# then concat + the final mix (AAC 320k). Re-running skips finished chunks; delete a chunk to re-render it.
#   bash learn/tools/nlesson_render.sh learn/episodes/E2AL-N01 n01 [CH=450] [CONC=2]
set -e
EP=$1; K=$2; CH=${CH:-450}; CONC=${CONC:-2}
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
PUB=${PUBLIC_DIR:-/home/user/e2a-tiktok-media/template/public}
W=/tmp/v005les/render-$K; B=/tmp/v005les/bundle-$K   # per lesson: the bundle copies public/ at build time (a shared bundle missed the N02 mix)
mkdir -p $W
P=$EP/props.json
# MASTER PROMPT v2 PHASE 5: the rules gate runs before any render. BLOCKED stops here unless ALLOW_BLOCKED=1
# (a review candidate may be rendered, it is then labelled BLOCKED in the delivery, never approved).
if ! python3 ../tools/learn_rules/gate.py episode $EP --audio --out $EP/qc; then
  [ "${ALLOW_BLOCKED:-0}" = "1" ] || { echo "RULES GATE: BLOCKED -> fix or document exceptions ($EP/qc/RULES_REPORT.md)"; exit 2; }
  echo "RULES GATE: BLOCKED, rendering anyway as a REVIEW CANDIDATE (ALLOW_BLOCKED=1)"
fi
if [ ! -f $B/index.html ]; then
  npx remotion bundle src/index.ts --public-dir=$PUB --out-dir=$B --log=error
fi
N=$(python3 -c "import json,math;m=json.load(open('$EP/meta.json'));print(math.ceil(m['duration']*30))")
for ((a=0; a<N; a+=CH)); do
  b=$((a+CH-1)); [ $b -ge $N ] && b=$((N-1))
  f=$W/c$(printf %05d $a).mp4
  [ -s $f ] && continue
  flock /tmp/e2a_render.lock timeout 1260 npx remotion render $B E2ALearn $f.part.mp4 --props=$P --frames=$a-$b --gl=swangle \
    --browser-executable=$HS --concurrency=$CONC --timeout=240000 --log=error --muted --codec=h264 --crf=16 --pixel-format=yuv420p
  mv $f.part.mp4 $f
  echo "chunk $a-$b done $(date +%T)"
done
ls $W/c*.mp4 | sed 's/^/file /' > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c copy $W/video.mp4
ffmpeg -v error -y -i $W/video.mp4 -i $PUB/v005-lessons/$K/mix.final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart $W/master.mp4
echo "DONE $N frames -> $W/master.mp4"

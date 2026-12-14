#!/usr/bin/env bash
# Resumable chunked render of E2A Originals EP02 Iverson Cut (plates or reel; COMP env = composition id) (video only, muted; audio is muxed by _final-elevcurry.sh).
#   bash tactical/episodes/elevcurry/_render-ivcut.sh PROPS.json WORKDIR [FROM] [TO] [CONC]
set -euo pipefail
cd "$(dirname "$0")/../../.."
PROPS=$1; W=$2; FROM=${3:-0}; TO=${4:-1097}; CONC=${5:-4}; STEP=300
BR=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
BUNDLE=${BUNDLE:-/tmp/iv/bundle}; COMP=${COMP:-Tactical3D}
mkdir -p "$W"
for ((a=FROM; a<=TO; a+=STEP)); do
  b=$((a+STEP-1)); ((b>TO)) && b=$TO
  out=$(printf "%s/c_%05d.mp4" "$W" "$a")
  [[ -s "$out" ]] && continue
  echo "[render] $a-$b $(date +%T)"
  npx remotion render "$BUNDLE" "$COMP" "$out.tmp.mp4" --props="$PROPS" --frames=$a-$b --gl=swangle \
    --browser-executable=$BR --concurrency=$CONC --timeout=240000 --muted --crf=16 --log=error
  mv "$out.tmp.mp4" "$out"
done
ls "$W"/c_*.mp4 | sed "s/^/file '/; s/$/'/" > "$W/list.txt"
echo "[render] done $(date +%T)"

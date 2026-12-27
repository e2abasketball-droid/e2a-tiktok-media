#!/usr/bin/env bash
# MDS render helper: ONE render at a time on this machine (flock), swangle GL, headless shell, timing + peak memory log.
# Usage: tools/mds/render.sh <CompositionId> <out.mp4|out.png> [extra remotion args...]
#   still:   tools/mds/render.sh MdsTransitionGallery out.png --frame=40      (uses `remotion still`)
#   preview: PREVIEW=1 tools/mds/render.sh Comp out.mp4   (scale 0.5, crf 28: fast check before the final)
# Output is yuv420p, tv range, bt709 (upload-ready; before 27 Dec renders came out yuvj420p and need a re-encode).
set -euo pipefail
COMP=$1; OUT=$2; shift 2
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
CHROME=${CHROME:-$(ls /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1)}
LOCK=${MDS_RENDER_LOCK:-/tmp/mds-render.lock}
mkdir -p "$(dirname "$OUT")"; OUT=$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")
cd "$ROOT/template"
LOG="${OUT%.*}.render.log"
case "$OUT" in
  *.png|*.jpg|*.jpeg) CMD=(npx remotion still src/index.ts "$COMP" "$OUT" --gl=swangle --browser-executable="$CHROME" --log=error "$@");;
  *) EXTRA=(); if [ "${PREVIEW:-0}" = 1 ]; then EXTRA=(--scale=0.5 --crf=28); else EXTRA=(--crf=16); fi
     CMD=(npx remotion render src/index.ts "$COMP" "$OUT" --gl=swangle --browser-executable="$CHROME" --codec=h264 --pixel-format=yuv420p --color-space=bt709 \
          --concurrency=${CONC:-3} --timeout=240000 --log=error "${EXTRA[@]}" "$@");;
esac
flock "$LOCK" /usr/bin/time -f "MDS_RENDER wall=%e s peak_rss=%M KB" "${CMD[@]}" 2> >(tee "$LOG" >&2)
echo "OK $OUT"

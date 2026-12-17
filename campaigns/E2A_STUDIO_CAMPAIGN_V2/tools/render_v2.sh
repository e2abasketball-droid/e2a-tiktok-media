#!/bin/bash
# Render StudioV2 reels (muted) then mux the mixes. ONLY="A_V2_COMMERCIAL ..." selects props. One render at a time.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); T=/home/user/e2a-tiktok-media/template
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
OUT=${OUT:-/tmp/v2s/out}; mkdir -p $OUT
cd $T; [ -n "$NOBUNDLE" ] || npx remotion bundle --out-dir /tmp/v2s/bundle2 > /tmp/v2s/b2.log 2>&1
for n in ${ONLY:-A_V2_COMMERCIAL B_V2_COMMERCIAL C_V2_COMMERCIAL A_V2_INTERNAL B_V2_INTERNAL C_V2_INTERNAL}; do
  npx remotion render /tmp/v2s/bundle2 StudioV2 $OUT/${n}_video.mp4 --props=$ROOT/12_REMOTION_COMPOSITIONS/${n}_props.json \
    --gl=swangle --browser-executable=$CH --concurrency=4 --timeout=240000 --muted --crf=17 > /tmp/v2s/render_$n.log 2>&1
  echo rendered $n
done

#!/bin/bash
# renders the 2-1-2 ROTATIONS diagnostics one at a time (never in parallel). RES="--scale=0.5" for half size.
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212rot/diag
for f in ${@:-$(ls $Z/*.json | xargs -n1 basename | sed 's/.json$//')}; do
  npx remotion render src/index.ts Tactical3DV2 $Z/$f.mp4 --props=$Z/$f.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=22 ${RES:-} > $Z/$f.log 2>&1
  echo "$f exit $?"
done

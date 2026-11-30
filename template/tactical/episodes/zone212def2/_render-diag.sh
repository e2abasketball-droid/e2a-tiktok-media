#!/bin/bash
# renders the 2-1-2 DEFENSE V2 diagnostics one at a time (never in parallel)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/zone212def2/diag
for f in ${@:-$(ls $Z/*.json | xargs -n1 basename | sed 's/.json$//')}; do
  npx remotion render src/index.ts Tactical3DV2 $Z/$f.mp4 --props=$Z/$f.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=22 ${RES:-} > $Z/$f.log 2>&1
  echo "$f exit $?"
done

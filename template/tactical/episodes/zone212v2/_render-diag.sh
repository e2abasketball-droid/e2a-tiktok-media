#!/bin/bash
# renders the five 2-1-2 V2 diagnostics one at a time (never in parallel)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for n in ${@:-e2a-212v2-diagA-opening e2a-212v2-diagB-shoot e2a-212v2-diagC-dump e2a-212v2-diagD-middle e2a-212v2-diagE-kick}; do
  npx remotion render src/index.ts Tactical3DV2 tactical/episodes/zone212v2/diag/$n.mp4 --props=tactical/episodes/zone212v2/diag/$n.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=20 > tactical/episodes/zone212v2/diag/$n.log 2>&1
  echo "$n exit $?"
done

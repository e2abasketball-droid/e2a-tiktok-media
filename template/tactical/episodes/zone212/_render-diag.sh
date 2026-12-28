#!/bin/bash
# renders the four 2-1-2 read diagnostics one at a time (never in parallel)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for n in e2a-212-read1-shoot e2a-212-read2-dump e2a-212-read3-middle e2a-212-read4-kick; do
  npx remotion render src/index.ts Tactical3DV2 tactical/episodes/zone212/diag/$n.mp4 --props=tactical/episodes/zone212/diag/$n.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=18 > tactical/episodes/zone212/diag/$n.log 2>&1
  echo "$n exit $?"
done

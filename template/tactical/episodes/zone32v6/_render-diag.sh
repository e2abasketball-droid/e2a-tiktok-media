#!/bin/bash
# renders the three 3-2 diagnostics one at a time (never in parallel)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for n in 32_zone_v6_diag_A_complete_play 32_zone_v6_diag_B_defensive_decision 32_zone_v6_diag_C_scoring_animation; do
  npx remotion render src/index.ts Tactical3DV2 tactical/episodes/zone32v6/diag/$n.mp4 --props=tactical/episodes/zone32v6/diag/$n.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=18 > tactical/episodes/zone32v6/diag/$n.log 2>&1
  echo "$n exit $?"
done

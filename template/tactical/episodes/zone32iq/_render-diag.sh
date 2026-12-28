#!/bin/bash
# renders the five 3-2 diagnostics one at a time (never in parallel)
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for n in 32_zone_initial_alignment 32_zone_high_post_entry 32_zone_help_rotation 32_zone_full_scoring_action 32_zone_ball_continuity; do
  npx remotion render src/index.ts Tactical3DV2 tactical/episodes/zone32iq/diag/$n.mp4 --props=tactical/episodes/zone32iq/diag/$n.json --muted --gl=swangle \
    --browser-executable=$CH --concurrency=2 --timeout=240000 --crf=18 > tactical/episodes/zone32iq/diag/$n.log 2>&1
  echo "$n exit $?"
done

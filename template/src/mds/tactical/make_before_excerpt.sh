#!/usr/bin/env bash
# DEMO B: cut the BEFORE excerpt (edit 9.9-20.9 s) from the approved V2 public render into template/public/twirl/mds/
# (gitignored: owner render, never committed). The source file is only read, never modified.
set -euo pipefail
SRC=${1:-/mnt/project-files/tactical-studio/E2A_TWIRL_ACTION/V2/E2A_Twirl_Action_V2_3D_Only_9x16.mp4}
OUT=$(cd "$(dirname "$0")/../../.." && pwd)/public/twirl/mds/twirl_v2_before_9.9-20.9.mp4
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -ss 9.9 -i "$SRC" -t 11.0 -c:v libx264 -crf 14 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k "$OUT"
echo "$OUT"
